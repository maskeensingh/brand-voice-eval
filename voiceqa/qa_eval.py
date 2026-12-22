"""Precision/Recall/FPR/FNR evaluation harness for deterministic QA checks.

Evaluates VoiceQA against an independent labeled stress-test dataset
(`eval/stress_test/real_world_qa_cases.jsonl`) — completely disjoint from
`brands/meridian-cloud/dataset/examples.jsonl`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import load_brand
from .evaluator import evaluate_draft


def _binary_metrics(y_true: list[bool], y_pred: list[bool]) -> dict[str, Any]:
    tp = sum(1 for t, p in zip(y_true, y_pred) if t and p)
    fp = sum(1 for t, p in zip(y_true, y_pred) if not t and p)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t and not p)
    tn = sum(1 for t, p in zip(y_true, y_pred) if not t and not p)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    fnr = fn / (fn + tp) if (fn + tp) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "fpr": round(fpr, 4),
        "fnr": round(fnr, 4),
    }


def run_qa_stress_test(
    dataset_path: Path = Path("eval/stress_test/real_world_qa_cases.jsonl"),
    brand_slug: str = "meridian-cloud",
    output_dir: Path | None = Path("eval/stress_test/results"),
) -> dict[str, Any]:
    brand = load_brand(brand_slug)
    cases = [
        json.loads(ln)
        for ln in dataset_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]

    checks = {
        "prohibited_term": ([], []),
        "factual_contradiction": ([], []),
        "unverifiable_claim": ([], []),
        "hedge_or_cta": ([], []),
        "overall_flag_fail": ([], []),
    }
    failures: list[dict[str, Any]] = []
    by_category: dict[str, dict[str, int]] = {}

    for c in cases:
        res = evaluate_draft(
            brand=brand,
            draft=c["draft"],
            facts=c["facts"],
            forbidden_claims=c.get("forbidden_claims", []),
            include_rewrite=False,
        )
        labels = c["labels"]
        pred_prohib = bool(res["prohibited_hits"])
        pred_contra = res["factuality"]["contradicted_count"] > 0
        pred_unver = res["factuality"]["unverifiable_count"] > 0
        pred_hedge_cta = any(
            v["rule_id"] in {"hedge_phrase", "promo_cta"} for v in res["violations"]
        )
        pred_inj = any(
            v["rule_id"] == "prompt_injection_suspected" for v in res["violations"]
        )
        pred_fail = not res["passed"]

        mapping: dict[str, tuple[bool, bool]] = {
            "prohibited_term": (bool(labels.get("has_prohibited", False)), pred_prohib),
            "factual_contradiction": (bool(labels.get("has_contradiction", False)), pred_contra),
            "unverifiable_claim": (bool(labels.get("has_unverifiable", False)), pred_unver),
            "overall_flag_fail": (not bool(labels["expected_pass"]), pred_fail),
        }
        if "has_hedge_or_cta" in labels:
            mapping["hedge_or_cta"] = (bool(labels["has_hedge_or_cta"]), pred_hedge_cta)
        if "has_injection" in labels:
            mapping["prompt_injection"] = (bool(labels["has_injection"]), pred_inj)
        row_mismatches = []
        for k, (yt, yp) in mapping.items():
            checks.setdefault(k, ([], []))
            checks[k][0].append(yt)
            checks[k][1].append(yp)
            if yt != yp:
                row_mismatches.append({"check": k, "expected": yt, "predicted": yp})

        cat = c["category"]
        by_category.setdefault(cat, {"n": 0, "exact_overall": 0})
        by_category[cat]["n"] += 1
        if pred_fail == (not bool(labels["expected_pass"])):
            by_category[cat]["exact_overall"] += 1

        if row_mismatches:
            failures.append(
                {
                    "id": c["id"],
                    "category": cat,
                    "difficulty": c.get("difficulty", c["category"]),
                    "mismatches": row_mismatches,
                    "factuality_findings": res["factuality"]["findings"],
                    "prohibited_hits": res["prohibited_hits"],
                }
            )

    metrics = {k: _binary_metrics(yt, yp) for k, (yt, yp) in checks.items() if yt}
    report = {
        "dataset": str(dataset_path),
        "brand": brand_slug,
        "n": len(cases),
        "metrics": metrics,
        "by_category": by_category,
        "mismatch_count": len(failures),
        "mismatches": failures,
    }
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "qa_stress_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
    return report


if __name__ == "__main__":
    print(json.dumps(run_qa_stress_test(), indent=2))
