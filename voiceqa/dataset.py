"""Dataset schema validation, quality gates, provenance enforcement, and manifests."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

from pydantic import BaseModel, Field, field_validator

from .leakage import LeakageReport, audit_dataset_leakage, tokenize

ALLOWED_SPLITS = {"train", "validation", "heldout"}
ALLOWED_LICENSE_TYPES = {
    "original_synthetic_demo",
    "client_licensed",
    "cc_by_4_0",
    "mit_authored",
}
BAD_ENDINGS = (":", "...", "…", ",", ";")
LOW_QUALITY_PATTERNS = [
    re.compile(r"\bwe'?d love to see what you\b", re.I),
    re.compile(r"\breach out to us on (?:twitter|x)\b", re.I),
    re.compile(r"\bdrop a query in the\b", re.I),
    re.compile(r"\bsubscribe to our\b", re.I),
    re.compile(r"\bthe result will be:\s*$", re.I),
]


class DatasetExample(BaseModel):
    id: str = Field(min_length=3)
    split: str
    doc_group: str = Field(min_length=2)
    category: str = Field(default="blog_paragraph")
    task: str = Field(min_length=15)
    facts: list[str] = Field(min_length=2)
    reference_response: str = Field(min_length=60)
    forbidden_claims: list[str] = Field(default_factory=list)
    terms: list[str] = Field(default_factory=list)
    provenance: dict[str, str]

    @field_validator("split")
    @classmethod
    def check_split(cls, v: str) -> str:
        if v not in ALLOWED_SPLITS:
            raise ValueError(f"split must be one of {sorted(ALLOWED_SPLITS)}, got {v!r}")
        return v

    @field_validator("facts")
    @classmethod
    def check_facts(cls, facts: list[str]) -> list[str]:
        cleaned = [f.strip() for f in facts if f and f.strip()]
        if len(cleaned) < 2:
            raise ValueError("Each example must provide at least 2 distinct source facts")
        return cleaned

    @field_validator("provenance")
    @classmethod
    def check_provenance(cls, p: dict[str, str]) -> dict[str, str]:
        required = {"license_type", "source", "author"}
        missing = required - set(p.keys())
        if missing:
            raise ValueError(f"Provenance missing required keys: {sorted(missing)}")
        if p["license_type"] not in ALLOWED_LICENSE_TYPES:
            raise ValueError(
                f"Unapproved license_type {p['license_type']!r}; allowed: {sorted(ALLOWED_LICENSE_TYPES)}"
            )
        return p


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON at {path}:{lineno}: {exc}") from exc
    return rows


def load_examples_any(path: Path) -> list[dict[str, Any]]:
    """Load JSONL or JSON array dataset files."""
    if path.suffix == ".jsonl":
        return load_jsonl(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array in {path}")
    return data


def format_task_prompt(task: str, facts: Sequence[str]) -> str:
    """Canonical user prompt format separating instructions from facts."""
    bullets = "\n".join(f"- {f}" for f in facts)
    return (
        f"{task.strip()}\n\n"
        "Use only the supplied facts below. Do not invent numbers, benchmarks, prices, "
        "dates, compliance claims, or product features that are not in the facts.\n\n"
        f"Supplied facts:\n{bullets}"
    )


def quality_check_example(
    ex: DatasetExample,
    prohibited_terms: Sequence[str] = (),
    allowed_terms: Sequence[str] = (),
) -> list[str]:
    issues: list[str] = []
    resp = ex.reference_response.strip()
    words = tokenize(resp)
    if len(words) < 25:
        issues.append(f"Response too short ({len(words)} words; min 25).")
    if len(words) > 160:
        issues.append(f"Response too long ({len(words)} words; max 160).")
    if resp.endswith(BAD_ENDINGS):
        issues.append(f"Response ends abruptly with '{resp[-3:]}'.")
    starts_with_allowed = any(
        resp.startswith(t) and len(t) >= 2 for t in list(allowed_terms) + list(ex.terms)
    )
    if (resp[0].islower() and not starts_with_allowed) or resp.startswith(("(", "*", "-", "|", "#")):
        issues.append("Response starts with fragment or markdown marker.")
    if not resp.endswith((".", "!", "?", '"', ")")):
        issues.append("Response lacks terminal punctuation.")
    for pat in LOW_QUALITY_PATTERNS:
        if pat.search(resp):
            issues.append(f"Matches low-quality promo/fragment pattern: {pat.pattern}")
    resp_low = resp.lower()
    for term in prohibited_terms:
        if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", resp_low, re.I):
            issues.append(f"Reference response contains prohibited term '{term}'.")
    return issues


def validate_dataset(
    path: Path,
    allowed_terms: Sequence[str] = (),
    prohibited_terms: Sequence[str] = (),
    use_semantic: bool = False,
) -> dict[str, Any]:
    """Run schema, provenance, quality, and leakage checks on a JSONL dataset."""
    raw_rows = load_jsonl(path)
    errors: list[str] = []
    quality_issues: list[dict[str, Any]] = []
    valid_models: list[DatasetExample] = []
    seen_ids: set[str] = set()

    for idx, row in enumerate(raw_rows):
        try:
            ex = DatasetExample(**row)
        except Exception as exc:
            errors.append(f"Row {idx} ({row.get('id', '?')}): schema error: {exc}")
            continue
        if ex.id in seen_ids:
            errors.append(f"Duplicate ID: {ex.id}")
            continue
        seen_ids.add(ex.id)
        q_issues = quality_check_example(
            ex, prohibited_terms=prohibited_terms, allowed_terms=allowed_terms
        )
        if q_issues:
            quality_issues.append({"id": ex.id, "issues": q_issues})
        valid_models.append(ex)

    dicts = [m.model_dump() for m in valid_models]
    leakage: LeakageReport = audit_dataset_leakage(
        dicts,
        allowed_terms=allowed_terms,
        use_semantic=use_semantic,
    )
    split_counts = dict(Counter(m.split for m in valid_models))
    category_counts = dict(Counter(m.category for m in valid_models))
    licenses = dict(Counter(m.provenance["license_type"] for m in valid_models))
    file_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()

    passed = (
        not errors
        and not quality_issues
        and leakage.passed
        and all(split_counts.get(s, 0) > 0 for s in ALLOWED_SPLITS)
    )
    return {
        "path": str(path),
        "dataset_sha256": file_sha256,
        "total_rows": len(raw_rows),
        "valid_rows": len(valid_models),
        "split_counts": split_counts,
        "category_counts": category_counts,
        "license_counts": licenses,
        "schema_errors": errors,
        "quality_issues": quality_issues,
        "leakage": leakage.to_dict(),
        "passed": passed,
    }


def write_manifest(path: Path, report: dict[str, Any]) -> Path:
    manifest_path = path.parent / "manifest.json"
    manifest_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return manifest_path
