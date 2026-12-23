"""Independent held-out evaluation for VoiceQA factuality & citation fixes (n=20).

Run directly:
    .venv/bin/python eval/heldout_factuality_v3/evaluate.py

NOTE: Synthetic developer-authored evaluation across 5 fictional SaaS companies
(CobaltDB, KestrelCI, LoomQueue, QuartzAuth, HarborVault). NOT production customer accuracy.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from voiceqa.config import load_brand
from voiceqa.evaluator import evaluate_draft


def _metrics(pairs: list[tuple[bool, bool]]) -> dict[str, float | int]:
    tp = sum(1 for y, p in pairs if y and p)
    fp = sum(1 for y, p in pairs if not y and p)
    fn = sum(1 for y, p in pairs if y and not p)
    tn = sum(1 for y, p in pairs if not y and not p)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "fpr": round(fpr, 4),
    }


def main() -> None:
    cases_path = Path(__file__).with_name("cases.jsonl")
    cases = [json.loads(ln) for ln in cases_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    brand = load_brand("northstar-api")

    contra_pairs: list[tuple[bool, bool]] = []
    unver_pairs: list[tuple[bool, bool]] = []
    policy_pairs: list[tuple[bool, bool]] = []
    false_support_total = 0
    false_support_hits = 0
    cite_total = 0
    cite_correct = 0
    policy_bad_cite = 0
    latencies_ms: list[float] = []
    failures: list[dict] = []

    for c in cases:
        t0 = time.perf_counter()
        res = evaluate_draft(
            brand=brand,
            draft=c["draft"],
            facts=c["facts"],
            forbidden_claims=c.get("forbidden_claims", []),
            include_rewrite=False,
        )
        latencies_ms.append((time.perf_counter() - t0) * 1000.0)
        findings = res["factuality"]["findings"]
        exp = c["expected"]

        # Factual contradiction (excluding policy_violation)
        pred_contra = any(f["status"] == "contradicted" and f["category"] != "forbidden_claim" for f in findings)
        pred_unver = any(f["status"] == "unverifiable" for f in findings)
        pred_policy = any(f["category"] == "forbidden_claim" for f in findings)

        contra_pairs.append((exp["contradiction"], pred_contra))
        unver_pairs.append((exp["unverifiable"], pred_unver))
        policy_pairs.append((exp["policy_violation"], pred_policy))

        # False-supported check
        fs_target = exp.get("false_support_target")
        if fs_target:
            false_support_total += 1
            if any(fs_target in f["claim"].lower() and f["status"] == "supported" for f in findings):
                false_support_hits += 1

        # Evidence citation accuracy (for factual findings, NOT forbidden_claim)
        exp_idx = exp.get("expected_source_idx")
        if exp_idx is not None:
            cite_total += 1
            if any(f["category"] != "forbidden_claim" and f["source_index"] == exp_idx for f in findings):
                cite_correct += 1

        # Policy unrelated citation guard
        bad_idx = exp.get("policy_must_not_cite")
        if bad_idx is not None:
            if any(f["category"] == "forbidden_claim" and f["source_index"] == bad_idx for f in findings):
                policy_bad_cite += 1

        if (pred_contra != exp["contradiction"]) or (pred_unver != exp["unverifiable"]) or (pred_policy != exp["policy_violation"]):
            failures.append({
                "id": c["id"],
                "expected": exp,
                "pred": {"contradiction": pred_contra, "unverifiable": pred_unver, "policy_violation": pred_policy},
                "findings": [(f["display_label"], f["category"], f["claim"], f["source_index"]) for f in findings],
            })

    report = {
        "suite": "heldout_factuality_v3",
        "n_cases": len(cases),
        "note": "Synthetic held-out evaluation across 5 fictional SaaS brands — NOT production customer performance.",
        "metrics": {
            "factual_contradiction": _metrics(contra_pairs),
            "unverifiable_claim": _metrics(unver_pairs),
            "policy_violation": _metrics(policy_pairs),
            "false_supported_rate": round(false_support_hits / false_support_total, 4) if false_support_total else 0.0,
            "false_supported_count": f"{false_support_hits}/{false_support_total}",
            "evidence_citation_accuracy": round(cite_correct / cite_total, 4) if cite_total else 0.0,
            "evidence_citation_count": f"{cite_correct}/{cite_total}",
            "unrelated_policy_citations": policy_bad_cite,
            "latency_mean_ms": round(sum(latencies_ms) / len(latencies_ms), 2),
            "latency_max_ms": round(max(latencies_ms), 2),
        },
        "failures": failures,
    }
    out_path = Path(__file__).with_name("results.json")
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
