"""Brand configuration, versioned rubrics, and schema validation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

ROOT = Path(__file__).resolve().parents[1]
BRANDS_DIR = ROOT / "brands"


class VoiceRule(BaseModel):
    id: str
    description: str
    severity: str = Field(default="warning", pattern=r"^(error|warning|info)$")
    examples_good: list[str] = Field(default_factory=list)
    examples_bad: list[str] = Field(default_factory=list)


class LengthPolicy(BaseModel):
    min_words: int = Field(default=25, ge=5)
    max_words: int = Field(default=140, ge=10)
    target_min_words: int = Field(default=40, ge=5)
    target_max_words: int = Field(default=110, ge=10)

    @model_validator(mode="after")
    def check_bounds(self) -> "LengthPolicy":
        if self.min_words > self.max_words:
            raise ValueError("min_words cannot exceed max_words")
        if self.target_min_words > self.target_max_words:
            raise ValueError("target_min_words cannot exceed target_max_words")
        return self


class BrandThresholds(BaseModel):
    overall_pass: float = Field(default=3.5, ge=1.0, le=5.0)
    voice_pass: float = Field(default=3.5, ge=1.0, le=5.0)
    factuality_pass: float = Field(default=4.0, ge=1.0, le=5.0)
    max_prohibited_hits: int = Field(default=0, ge=0)
    max_copy_ngram_ratio: float = Field(default=0.35, ge=0.0, le=1.0)
    block_ci_on_subjective_judge: bool = False


class BrandConfig(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{1,62}$")
    name: str
    version: str
    description: str
    audience: str
    license_note: str
    tone_summary: str
    voice_tenets: list[str] = Field(default_factory=list)
    style_rules: list[VoiceRule] = Field(default_factory=list)
    approved_terms: list[str] = Field(default_factory=list)
    prohibited_terms: list[str] = Field(default_factory=list)
    hedge_phrases: list[str] = Field(default_factory=list)
    preferred_contrasts: list[str] = Field(default_factory=list)
    length_policy: LengthPolicy = Field(default_factory=LengthPolicy)
    thresholds: BrandThresholds = Field(default_factory=BrandThresholds)
    source_docs: list[dict[str, str]] = Field(default_factory=list)
    example_bad_to_good: list[dict[str, str]] = Field(default_factory=list)
    rubric_file: str = "rubric.yaml"
    style_guide_file: str | None = "style_guide.md"
    dataset_file: str | None = "dataset/examples.jsonl"
    config_sha256: str = ""

    @field_validator("approved_terms", "prohibited_terms", "hedge_phrases")
    @classmethod
    def strip_empty(cls, values: list[str]) -> list[str]:
        return [v.strip() for v in values if v and v.strip()]


class RubricCriterion(BaseModel):
    id: str
    name: str
    weight: float = Field(gt=0.0, le=1.0)
    kind: str = Field(default="style", pattern=r"^(style|factuality|instruction|copy)$")
    description: str
    levels: dict[int, str]


class Rubric(BaseModel):
    version: str
    target_voice: str
    pass_threshold: float = Field(default=3.5, ge=1.0, le=5.0)
    criteria: list[RubricCriterion]
    calibration_notes: str = ""
    sha256: str = ""

    @model_validator(mode="after")
    def check_weights_sum(self) -> "Rubric":
        total = sum(c.weight for c in self.criteria)
        if abs(total - 1.0) > 1e-4:
            raise ValueError(f"Rubric weights must sum to 1.0 (got {total:.4f})")
        return self

    def weights(self) -> dict[str, float]:
        return {c.id: c.weight for c in self.criteria}


class LoadedBrand(BaseModel):
    config: BrandConfig
    rubric: Rubric
    brand_dir: Path
    style_guide: str = ""

    model_config = {"arbitrary_types_allowed": True}


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_rubric(path: Path) -> Rubric:
    raw = path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw) or {}
    if "scoring" in data and "pass_threshold" not in data:
        data["pass_threshold"] = data["scoring"].get("pass_threshold", 3.5)
    if "version" not in data:
        data["version"] = str(data.get("metadata", {}).get("version", "1.0"))
    if "target_voice" not in data:
        data["target_voice"] = str(data.get("metadata", {}).get("target_voice", "unknown"))
    if "calibration_notes" not in data and "scoring" in data:
        data["calibration_notes"] = data["scoring"].get("calibration_notes", "")
    criteria = []
    for item in data.get("criteria", []):
        levels_raw = item.get("levels", {})
        levels = {int(k): str(v) for k, v in levels_raw.items()}
        criteria.append(
            RubricCriterion(
                id=item["id"],
                name=item["name"],
                weight=float(item["weight"]),
                kind=item.get("kind", "style"),
                description=item.get("description", ""),
                levels=levels,
            )
        )
    return Rubric(
        version=str(data["version"]),
        target_voice=str(data["target_voice"]),
        pass_threshold=float(data.get("pass_threshold", 3.5)),
        criteria=criteria,
        calibration_notes=str(data.get("calibration_notes", "")),
        sha256=_sha256_text(raw),
    )


def load_brand(slug_or_path: str | Path, brands_dir: Path = BRANDS_DIR) -> LoadedBrand:
    candidate = Path(slug_or_path)
    brand_dir = candidate if candidate.is_dir() else brands_dir / str(slug_or_path)
    cfg_path = brand_dir / "brand.yaml"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Brand configuration not found: {cfg_path}")
    raw = cfg_path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw) or {}
    config = BrandConfig(**data, config_sha256=_sha256_text(raw))
    rubric = load_rubric(brand_dir / config.rubric_file)
    style_guide = ""
    if config.style_guide_file:
        sg_path = brand_dir / config.style_guide_file
        if sg_path.exists():
            style_guide = sg_path.read_text(encoding="utf-8")
    return LoadedBrand(
        config=config,
        rubric=rubric,
        brand_dir=brand_dir,
        style_guide=style_guide,
    )


def list_brands(brands_dir: Path = BRANDS_DIR) -> list[dict[str, Any]]:
    if not brands_dir.exists():
        return []
    items = []
    for entry in sorted(brands_dir.iterdir()):
        if not entry.is_dir() or not (entry / "brand.yaml").exists():
            continue
        brand = load_brand(entry)
        items.append(
            {
                "slug": brand.config.slug,
                "name": brand.config.name,
                "version": brand.config.version,
                "description": brand.config.description,
                "audience": brand.config.audience,
                "rubric_version": brand.rubric.version,
                "config_sha256": brand.config.config_sha256,
                "rubric_sha256": brand.rubric.sha256,
                "has_dataset": bool(
                    brand.config.dataset_file
                    and (entry / brand.config.dataset_file).exists()
                ),
            }
        )
    return items


def save_brand_config(
    data: dict[str, Any],
    rubric_data: dict[str, Any] | None = None,
    style_guide: str | None = None,
    brands_dir: Path = BRANDS_DIR,
) -> LoadedBrand:
    """Validate and persist a brand configuration bundle to disk."""
    config = BrandConfig(**data)
    brand_dir = brands_dir / config.slug
    brand_dir.mkdir(parents=True, exist_ok=True)
    payload = config.model_dump(exclude={"config_sha256"})
    cfg_path = brand_dir / "brand.yaml"
    cfg_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    if rubric_data is not None:
        rubric_path = brand_dir / config.rubric_file
        rubric_path.write_text(
            yaml.safe_dump(rubric_data, sort_keys=False), encoding="utf-8"
        )
    elif not (brand_dir / config.rubric_file).exists():
        default_rubric = BRANDS_DIR / "meridian-cloud" / "rubric.yaml"
        if default_rubric.exists():
            (brand_dir / config.rubric_file).write_text(
                default_rubric.read_text(encoding="utf-8"), encoding="utf-8"
            )
    if style_guide is not None and config.style_guide_file:
        (brand_dir / config.style_guide_file).write_text(style_guide, encoding="utf-8")
    return load_brand(brand_dir, brands_dir=brands_dir)


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
