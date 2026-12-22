"""FastAPI backend for Brand Voice QA & Enforcement MVP."""

from __future__ import annotations

import hmac
import json
import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.types import ASGIApp

from .cli import extract_markdown_sections
from .config import BRANDS_DIR, list_brands, load_brand, save_brand_config
from .dataset import validate_dataset
from .evaluator import evaluate_draft
from .judge import (
    REVIEWER_INSTRUCTIONS,
    analyze_multi_reviewer_calibration,
    measure_judge_calibration,
)
from .providers import DeterministicRuleRewriter
from .report_export import (
    build_review_report_data,
    render_review_report_markdown,
    serialize_review_report_json,
)
from .security import (
    ALLOWED_UPLOAD_EXTS,
    MAX_UPLOAD_BYTES,
    safe_resolve_within,
    sanitize_filename,
)
from .storage import DEFAULT_DB_PATH, Storage

DASHBOARD_DIR = Path(__file__).resolve().parent / "dashboard"


class _LocalSecurityMiddleware(BaseHTTPMiddleware):
    """Adds security headers, 1 MB max body check, optional bearer-token auth
    (`VOICEQA_API_KEY`), and lightweight in-memory per-IP rate limiting.
    """

    def __init__(
        self,
        app: ASGIApp,
        api_key: str = "",
        rate_limit_per_min: int = 120,
        max_body_bytes: int = 1024 * 1024,
    ) -> None:
        super().__init__(app)
        self.api_key = api_key
        self.rate_limit_per_min = rate_limit_per_min
        self.max_body_bytes = max_body_bytes
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):  # type: ignore[no-untyped-def]
        path = request.url.path
        # 1. Body size check before JSON parsing
        cl = request.headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > self.max_body_bytes:
            return JSONResponse({"detail": "Request body exceeds 1 MB limit."}, status_code=413)

        # 2. Per-IP sliding-window rate limit for API routes (keep /api/health unthrottled for probes)
        if path.startswith("/api/") and path != "/api/health" and self.rate_limit_per_min > 0:
            client_ip = request.client.host if request.client else "unknown"
            now = time.monotonic()
            bucket = self._hits[client_ip]
            while bucket and now - bucket[0] > 60.0:
                bucket.popleft()
            if len(bucket) >= self.rate_limit_per_min:
                return JSONResponse(
                    {"detail": "Rate limit exceeded. Retry shortly."},
                    status_code=429,
                    headers={"Retry-After": "60"},
                )
            bucket.append(now)

        # 3. Optional bearer-token auth (off by default for local-only demos)
        if self.api_key and path.startswith("/api/") and path != "/api/health":
            auth = request.headers.get("authorization", "")
            expected = f"Bearer {self.api_key}"
            if not hmac.compare_digest(auth, expected):
                return JSONResponse({"detail": "Unauthorized."}, status_code=401)

        response: Response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; "
            "img-src 'self' data:; object-src 'none'; base-uri 'self'"
        )
        return response


class _CompatFastAPI(FastAPI):
    """Compat wrapper for FastAPI 0.104 + Starlette >=0.40 Middleware 3-tuples."""

    def build_middleware_stack(self) -> ASGIApp:
        debug = self.debug
        error_handler = None
        exception_handlers: dict[Any, Any] = {}
        for key, value in self.exception_handlers.items():
            if key in (500, Exception):
                error_handler = value
            else:
                exception_handlers[key] = value
        middleware = (
            [Middleware(ServerErrorMiddleware, handler=error_handler, debug=debug)]
            + self.user_middleware
            + [Middleware(ExceptionMiddleware, handlers=exception_handlers, debug=debug)]
        )
        app: ASGIApp = self.router
        for mw in reversed(middleware):
            if hasattr(mw, "cls") and hasattr(mw, "kwargs"):
                app = mw.cls(app=app, *getattr(mw, "args", ()), **mw.kwargs)
            elif hasattr(mw, "cls") and hasattr(mw, "options"):
                app = mw.cls(app=app, **mw.options)
            else:
                cls, options = mw
                app = cls(app=app, **options)
        return app


class LintRequest(BaseModel):
    brand: str = "meridian-cloud"
    draft: str = Field(min_length=1, max_length=50000)
    facts: list[str] = Field(default_factory=list, max_length=100)
    task: str = Field(default="Write clear technical copy matching the brand voice.", max_length=2000)
    forbidden_claims: list[str] = Field(default_factory=list, max_length=50)
    include_rewrite: bool = True
    save_history: bool = True
    tenant_id: str = Field(default="default", pattern=r"^[a-zA-Z0-9_-]{1,64}$")


class UploadDocumentRequest(BaseModel):
    brand: str = "meridian-cloud"
    filename: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=MAX_UPLOAD_BYTES)
    facts: list[str] = Field(default_factory=list, max_length=100)
    tenant_id: str = Field(default="default", pattern=r"^[a-zA-Z0-9_-]{1,64}$")

    @field_validator("filename")
    @classmethod
    def check_filename(cls, v: str) -> str:
        return sanitize_filename(v, ALLOWED_UPLOAD_EXTS)


class ReferenceUploadRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=MAX_UPLOAD_BYTES)
    tenant_id: str = Field(default="default", pattern=r"^[a-zA-Z0-9_-]{1,64}$")

    @field_validator("filename")
    @classmethod
    def check_filename(cls, v: str) -> str:
        return sanitize_filename(v, ALLOWED_UPLOAD_EXTS)


class ExportReportRequest(BaseModel):
    brand: str = "meridian-cloud"
    draft: str = Field(min_length=1, max_length=50000)
    facts: list[str] = Field(default_factory=list, max_length=100)
    forbidden_claims: list[str] = Field(default_factory=list, max_length=50)
    format: str = Field(default="markdown", pattern=r"^(markdown|json)$")
    include_rewrite: bool = True


class BrandCreateRequest(BaseModel):
    slug: str
    name: str
    version: str = "1.0.0"
    description: str = ""
    audience: str = "Backend and platform engineers"
    license_note: str = "Customer-supplied brand configuration"
    tone_summary: str = "Direct, technically grounded, candid about tradeoffs."
    voice_tenets: list[str] = Field(default_factory=list)
    approved_terms: list[str] = Field(default_factory=list)
    prohibited_terms: list[str] = Field(default_factory=list)
    hedge_phrases: list[str] = Field(default_factory=list)
    preferred_contrasts: list[str] = Field(
        default_factory=lambda: ["tradeoff", "cost", "limit", "however", "instead", "requires"]
    )
    style_guide: str | None = None


class HumanRatingRequest(BaseModel):
    benchmark_id: str = Field(min_length=1, max_length=120, pattern=r"^[a-zA-Z0-9_-]+$")
    case_id: str = Field(min_length=1, max_length=64)
    candidate_label: str = Field(pattern=r"^[A-Z]$")
    rater_id: str = Field(min_length=1, max_length=64)
    score: int = Field(ge=1, le=5)
    criterion_scores: dict[str, int] = Field(default_factory=dict)
    factuality_ok: bool = True
    copied_facts_verbatim: bool = False
    notes: str = Field(default="", max_length=1000)
    tenant_id: str = Field(default="default", pattern=r"^[a-zA-Z0-9_-]{1,64}$")


class CalibrationRequest(BaseModel):
    human_scores: list[int]
    judge_scores: list[int]
    threshold: float = Field(default=0.70, ge=0.0, le=1.0)


def create_app(
    brands_dir: Path = BRANDS_DIR,
    db_path: Path = DEFAULT_DB_PATH,
    api_key: str | None = None,
    rate_limit_per_min: int | None = None,
) -> FastAPI:
    app = _CompatFastAPI(
        title="Brand Voice QA & Enforcement API",
        version="0.1.0",
        description=(
            "Validate technical B2B SaaS drafts for brand voice consistency, "
            "prohibited terminology, and factual grounding against supplied evidence."
        ),
    )
    resolved_key = os.environ.get("VOICEQA_API_KEY", "") if api_key is None else api_key
    resolved_rl = (
        int(os.environ.get("VOICEQA_RATE_LIMIT_PER_MIN", "120"))
        if rate_limit_per_min is None
        else rate_limit_per_min
    )
    app.add_middleware(
        _LocalSecurityMiddleware,
        api_key=resolved_key,
        rate_limit_per_min=resolved_rl,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["Content-Type", "Authorization"],
    )
    store = Storage(db_path=db_path)

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": "0.1.0",
            "auth_enabled": bool(resolved_key),
            "deployment_mode": (
                "single_key_private_pilot_only"
                if resolved_key
                else "local_only_do_not_expose_publicly"
            ),
            "rate_limit_per_min": resolved_rl,
            "brands_count": len(list_brands(brands_dir)),
            "db_path": str(store.db_path),
        }

    @app.get("/api/brands")
    def get_brands() -> dict[str, Any]:
        return {"brands": list_brands(brands_dir)}

    @app.get("/api/brands/{slug}")
    def get_brand_detail(slug: str) -> dict[str, Any]:
        try:
            brand = load_brand(slug, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {
            "config": brand.config.model_dump(),
            "rubric": brand.rubric.model_dump(),
            "style_guide": brand.style_guide,
        }

    @app.post("/api/brands", status_code=201)
    def create_or_update_brand(req: BrandCreateRequest) -> dict[str, Any]:
        payload = req.model_dump(exclude={"style_guide"})
        try:
            brand = save_brand_config(
                payload,
                style_guide=req.style_guide,
                brands_dir=brands_dir,
            )
        except Exception as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {
            "slug": brand.config.slug,
            "version": brand.config.version,
            "config_sha256": brand.config.config_sha256,
        }

    @app.get("/api/brands/{slug}/dataset/validate")
    def validate_brand_dataset(slug: str) -> dict[str, Any]:
        try:
            brand = load_brand(slug, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        if not brand.config.dataset_file:
            raise HTTPException(status_code=404, detail=f"Brand '{slug}' has no dataset configured.")
        ds_path = brand.brand_dir / brand.config.dataset_file
        if not ds_path.exists():
            raise HTTPException(status_code=404, detail=f"Dataset file missing: {ds_path}")
        return validate_dataset(
            ds_path,
            allowed_terms=brand.config.approved_terms,
            prohibited_terms=brand.config.prohibited_terms,
            use_semantic=False,
        )

    @app.post("/api/lint")
    def lint_draft(req: LintRequest) -> dict[str, Any]:
        try:
            brand = load_brand(req.brand, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        result = evaluate_draft(
            brand=brand,
            draft=req.draft,
            facts=req.facts,
            task=req.task,
            forbidden_claims=req.forbidden_claims,
            rewrite_provider=DeterministicRuleRewriter(),
            include_rewrite=req.include_rewrite,
        )
        run_id = None
        if req.save_history:
            run_id = store.save_lint_run(
                brand_slug=brand.config.slug,
                brand_version=brand.config.version,
                draft=req.draft,
                facts=req.facts,
                result=result,
                tenant_id=req.tenant_id,
            )
        return {"run_id": run_id, **result}

    @app.get("/api/history")
    def get_lint_history(
        brand: str | None = Query(default=None),
        limit: int = Query(default=20, ge=1, le=100),
        tenant_id: str = Query(default="default"),
    ) -> dict[str, Any]:
        return {
            "runs": store.list_lint_runs(
                brand_slug=brand, limit=limit, tenant_id=tenant_id
            )
        }

    @app.get("/api/benchmarks")
    def get_benchmarks(
        brand: str | None = Query(default=None),
        limit: int = Query(default=20, ge=1, le=50),
        tenant_id: str = Query(default="default"),
    ) -> dict[str, Any]:
        runs = store.list_benchmark_runs(
            brand_slug=brand, limit=limit, tenant_id=tenant_id
        )
        # Also expose latest on-disk benchmark summaries if not yet saved in DB
        disk_summaries = []
        bench_root = Path(__file__).resolve().parents[1] / "eval" / "benchmarks"
        if bench_root.exists():
            import json

            for summary_path in sorted(bench_root.glob("*/benchmark_summary.json"), reverse=True):
                try:
                    data = json.loads(summary_path.read_text(encoding="utf-8"))
                    if not brand or data.get("brand") == brand:
                        disk_summaries.append({"name": summary_path.parent.name, **data})
                except Exception:
                    continue
        return {"db_runs": runs, "disk_benchmarks": disk_summaries}

    @app.post("/api/ratings", status_code=201)
    def submit_human_rating(req: HumanRatingRequest) -> dict[str, Any]:
        for ck, cv in req.criterion_scores.items():
            if not (1 <= int(cv) <= 5):
                raise HTTPException(status_code=400, detail=f"Invalid criterion score for '{ck}': {cv}")
        try:
            rid = store.save_human_rating(
                benchmark_id=req.benchmark_id,
                case_id=req.case_id,
                candidate_label=req.candidate_label,
                rater_id=req.rater_id,
                score=req.score,
                criterion_scores=req.criterion_scores,
                factuality_ok=req.factuality_ok,
                copied_facts_verbatim=req.copied_facts_verbatim,
                notes=req.notes,
                tenant_id=req.tenant_id,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"rating_id": rid}

    @app.post("/api/lint/upload")
    def lint_uploaded_document(req: UploadDocumentRequest) -> dict[str, Any]:
        """Safely lint an uploaded Markdown or plain-text document section by section."""
        try:
            brand = load_brand(req.brand, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        if len(req.content.encode("utf-8")) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Uploaded document exceeds 512 KB limit.")
        sections = extract_markdown_sections(req.content)
        if not sections:
            raise HTTPException(status_code=400, detail="No substantive prose sections found in document.")
        results = []
        blocking_errors = 0
        warnings = 0
        for line_no, heading, prose in sections:
            res = evaluate_draft(
                brand=brand,
                draft=prose,
                facts=req.facts,
                include_rewrite=False,
            )
            high_errs = [v for v in res["violations"] if v["severity"] == "error" and v["confidence"] == "high"]
            warns = [v for v in res["violations"] if not (v["severity"] == "error" and v["confidence"] == "high")]
            blocking_errors += len(high_errs)
            warnings += len(warns)
            results.append(
                {
                    "line": line_no,
                    "heading": heading,
                    "overall_score": res["overall_score"],
                    "voice_score": res["voice_score"],
                    "factuality_score": res["factuality_score"],
                    "passed": res["passed"],
                    "violations": res["violations"],
                    "factuality": res["factuality"],
                }
            )
        return {
            "filename": req.filename,
            "brand": brand.config.slug,
            "sections_checked": len(results),
            "blocking_errors": blocking_errors,
            "warnings": warnings,
            "passed": blocking_errors == 0,
            "sections": results,
        }

    @app.get("/api/review-pack/{benchmark_id}")
    def get_review_pack(benchmark_id: str) -> dict[str, Any]:
        """Return anonymized blind packet and rating instructions (NEVER the answer key)."""
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", benchmark_id):
            raise HTTPException(status_code=400, detail="Invalid benchmark_id.")
        pack_path = (
            Path(__file__).resolve().parents[1]
            / "eval"
            / "benchmarks"
            / benchmark_id
            / "blind_human_eval_pack.json"
        )
        if not pack_path.exists():
            raise HTTPException(status_code=404, detail=f"Review pack not found for '{benchmark_id}'.")
        packets = json.loads(pack_path.read_text(encoding="utf-8"))
        return {
            "benchmark_id": benchmark_id,
            "instructions": REVIEWER_INSTRUCTIONS,
            "packets": packets,
            "note": "Candidates A/B/C are randomly shuffled and blinded. Answer key is withheld.",
        }

    @app.get("/api/calibration/{benchmark_id}")
    def get_calibration_report(
        benchmark_id: str,
        unblind: bool = Query(default=False),
        threshold: float = Query(default=0.70, ge=0.0, le=1.0),
        tenant_id: str = Query(default="default"),
    ) -> dict[str, Any]:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", benchmark_id):
            raise HTTPException(status_code=400, detail="Invalid benchmark_id.")
        ratings = store.list_human_ratings(benchmark_id=benchmark_id, tenant_id=tenant_id)
        bench_dir = Path(__file__).resolve().parents[1] / "eval" / "benchmarks" / benchmark_id
        key_path = bench_dir / "blind_human_eval_key.json"
        answer_key = json.loads(key_path.read_text(encoding="utf-8")) if key_path.exists() else None
        judge_by_item: dict[tuple[str, str], dict[str, int]] = {}
        if answer_key and bench_dir.exists():
            # Map judge scores back onto blinded (case_id, label) pairs
            cond_eval: dict[str, dict[str, dict[str, Any]]] = {}
            for cond_file in bench_dir.glob("*_evaluated.json"):
                cond_name = cond_file.name.replace("_evaluated.json", "")
                cond_eval[cond_name] = {
                    r["id"]: r["eval"].get("judge") or {}
                    for r in json.loads(cond_file.read_text(encoding="utf-8"))
                }
            for cid, lmap in answer_key.items():
                for label, cond_name in lmap.items():
                    j = cond_eval.get(cond_name, {}).get(cid) or {}
                    if "weighted_score" in j:
                        entry = {"overall": j["weighted_score"]}
                        for ck, cv in (j.get("scores") or {}).items():
                            entry[ck] = int(cv)
                        judge_by_item[(cid, label)] = entry
        return analyze_multi_reviewer_calibration(
            ratings=ratings,
            judge_by_item=judge_by_item or None,
            answer_key=answer_key if unblind else None,
            threshold=threshold,
        )

    @app.get("/api/stress-test")
    def get_stress_test_report() -> dict[str, Any]:
        report_path = (
            Path(__file__).resolve().parents[1]
            / "eval"
            / "stress_test"
            / "results"
            / "qa_stress_report.json"
        )
        if not report_path.exists():
            raise HTTPException(status_code=404, detail="Stress test report not generated yet.")
        return json.loads(report_path.read_text(encoding="utf-8"))

    @app.post("/api/brands/{slug}/references", status_code=201)
    def upload_brand_reference(slug: str, req: ReferenceUploadRequest) -> dict[str, Any]:
        try:
            brand = load_brand(slug, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        if len(req.content.encode("utf-8")) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Reference file exceeds 512 KB cap.")
        refs_dir = safe_resolve_within(brand.brand_dir, f"references/{req.tenant_id}")
        refs_dir.mkdir(parents=True, exist_ok=True)
        target = safe_resolve_within(refs_dir, req.filename)
        target.write_text(req.content, encoding="utf-8")
        return {
            "brand": slug,
            "tenant_id": req.tenant_id,
            "filename": req.filename,
            "bytes": len(req.content.encode("utf-8")),
        }

    @app.get("/api/brands/{slug}/references")
    def list_brand_references(
        slug: str,
        tenant_id: str = Query(default="default", pattern=r"^[a-zA-Z0-9_-]{1,64}$"),
    ) -> dict[str, Any]:
        try:
            brand = load_brand(slug, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        refs_dir = safe_resolve_within(brand.brand_dir, f"references/{tenant_id}")
        if not refs_dir.exists():
            return {"brand": slug, "tenant_id": tenant_id, "references": []}
        items = [
            {"filename": p.name, "bytes": p.stat().st_size}
            for p in sorted(refs_dir.iterdir())
            if p.is_file() and p.suffix.lower() in ALLOWED_UPLOAD_EXTS
        ]
        return {"brand": slug, "tenant_id": tenant_id, "references": items}

    @app.post("/api/report/export")
    def export_review_report(req: ExportReportRequest) -> Response:
        try:
            brand = load_brand(req.brand, brands_dir=brands_dir)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        evaluation = evaluate_draft(
            brand=brand,
            draft=req.draft,
            facts=req.facts,
            forbidden_claims=req.forbidden_claims,
            rewrite_provider=DeterministicRuleRewriter(),
            include_rewrite=req.include_rewrite,
        )
        data = build_review_report_data(
            brand_slug=brand.config.slug,
            brand_version=brand.config.version,
            draft=req.draft,
            facts=req.facts,
            evaluation=evaluation,
        )
        if req.format == "json":
            return PlainTextResponse(
                content=serialize_review_report_json(data),
                media_type="application/json",
                headers={"Content-Disposition": f'attachment; filename="{brand.config.slug}-review.json"'},
            )
        return PlainTextResponse(
            content=render_review_report_markdown(data),
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": f'attachment; filename="{brand.config.slug}-review.md"'},
        )

    @app.post("/api/calibrate")
    def calibrate(req: CalibrationRequest) -> dict[str, Any]:
        try:
            return measure_judge_calibration(
                human_scores=req.human_scores,
                judge_scores=req.judge_scores,
                threshold=req.threshold,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if DASHBOARD_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(DASHBOARD_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(str(DASHBOARD_DIR / "index.html"))

    return app


app = create_app()
