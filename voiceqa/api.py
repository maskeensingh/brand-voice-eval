"""FastAPI backend for Brand Voice QA & Enforcement MVP."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware import Middleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.types import ASGIApp

from .config import BRANDS_DIR, list_brands, load_brand, save_brand_config
from .dataset import validate_dataset
from .evaluator import evaluate_draft
from .judge import measure_judge_calibration
from .providers import DeterministicRuleRewriter
from .storage import DEFAULT_DB_PATH, Storage

DASHBOARD_DIR = Path(__file__).resolve().parent / "dashboard"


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
    draft: str = Field(min_length=1)
    facts: list[str] = Field(default_factory=list)
    task: str = "Write clear technical copy matching the brand voice."
    forbidden_claims: list[str] = Field(default_factory=list)
    include_rewrite: bool = True
    save_history: bool = True
    tenant_id: str = "default"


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
    benchmark_id: str
    case_id: str
    candidate_label: str
    rater_id: str
    score: int = Field(ge=1, le=5)
    factuality_ok: bool = True
    notes: str = ""
    tenant_id: str = "default"


class CalibrationRequest(BaseModel):
    human_scores: list[int]
    judge_scores: list[int]
    threshold: float = Field(default=0.70, ge=0.0, le=1.0)


def create_app(
    brands_dir: Path = BRANDS_DIR,
    db_path: Path = DEFAULT_DB_PATH,
) -> FastAPI:
    app = _CompatFastAPI(
        title="Brand Voice QA & Enforcement API",
        version="0.1.0",
        description=(
            "Validate technical B2B SaaS drafts for brand voice consistency, "
            "prohibited terminology, and factual grounding against supplied evidence."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["Content-Type"],
    )
    store = Storage(db_path=db_path)

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": "0.1.0",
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
        try:
            rid = store.save_human_rating(
                benchmark_id=req.benchmark_id,
                case_id=req.case_id,
                candidate_label=req.candidate_label,
                rater_id=req.rater_id,
                score=req.score,
                factuality_ok=req.factuality_ok,
                notes=req.notes,
                tenant_id=req.tenant_id,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"rating_id": rid}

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
