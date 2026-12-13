"""Deterministic style proxies, not factuality or human preference judgments."""

import argparse, json, re, hashlib
from pathlib import Path
import yaml

FLUFF = r"\b(?:in today's world|seamless|leverage|unlock|paradigm|delve|holistic|robust|best practices?|supercharge|empower|game-changing)\b"
OPINION = r"\b(?:should|must|avoid|don't|never|prefer|recommend|better|worse|overrated|underrated)\b"
TECH = r"\b(?:\d+(?:\.\d+)?\s*(?:ms|GB|MB|GHz)|v?\d+\.\d+\.\d+|TCP|UDP|HTTP|TLS|AWS|GCP|Azure|Docker|Kubernetes|Linux|Postgres)\b"


def score(text, reference, terms):
    text = text.replace("’", "'")
    n = len(text.split())
    ratio = n / max(len(reference.split()), 1)
    if n < 10:
        return dict.fromkeys(
            ["concision", "product_opinion", "technical_specificity", "anti_fluff"], 1
        )
    opinion = len(set(x.lower() for x in re.findall(OPINION, text, re.I)))
    technical = {x.lower() for x in re.findall(TECH, text, re.I)}
    technical.update(
        t.lower()
        for t in terms
        if re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text, re.I)
    )
    fluff = len(re.findall(FLUFF, text, re.I))
    return {
        "concision": (
            2
            if ratio < 0.4
            else (
                5
                if ratio <= 1.2
                else (
                    4
                    if ratio <= 1.5
                    else 3 if ratio <= 1.8 else 2 if ratio <= 2.5 else 1
                )
            )
        ),
        "product_opinion": min(5, 1 + opinion),
        "technical_specificity": min(5, 1 + len(technical) // 2),
        "anti_fluff": max(1, 5 - fluff),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--outputs", required=True)
    p.add_argument("--set", default="eval/golden_set.jsonl")
    p.add_argument("--rubric", default="eval/rubric.yaml")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    cases = [json.loads(l) for l in Path(a.set).read_text().splitlines() if l.strip()]
    outputs = json.loads(Path(a.outputs).read_text())
    criteria = yaml.safe_load(Path(a.rubric).read_text())["criteria"]
    weights = {c["id"]: c["weight"] for c in criteria}
    if len({c["id"] for c in cases}) != len(cases):
        raise ValueError("Duplicate case IDs")
    if set(outputs) != {c["id"] for c in cases}:
        raise ValueError("Output IDs must exactly match evaluation IDs")
    if abs(sum(weights.values()) - 1) > 1e-6:
        raise ValueError("Weights must sum to one")
    terms = Path("eval/fly_raw/terminology.txt").read_text().splitlines()
    splits = {
        d["id"]: d["split"]
        for d in json.loads(Path("finetune/examples.json").read_text())
    }
    results = []
    for c in cases:
        if not isinstance(outputs[c["id"]], str) or not outputs[c["id"]].strip():
            raise ValueError("Missing or empty output: " + c["id"])
        scores = score(outputs[c["id"]], c["expected_output"], terms)
        results.append(
            {
                "case_id": c["id"],
                "split": splits[c["id"]],
                "criterion_scores": scores,
                "weighted_score": round(
                    sum(weights[k] * v for k, v in scores.items()), 6
                ),
            }
        )

    def summary(rows):
        return {
            "mean_score": sum(x["weighted_score"] for x in rows) / len(rows),
            "pass_rate": 100
            * sum(x["weighted_score"] >= 3.5 for x in rows)
            / len(rows),
            "per_criterion": {
                k: sum(x["criterion_scores"][k] for x in rows) / len(rows)
                for k in weights
            },
            "n": len(rows),
        }

    meta = Path(a.outputs + ".meta.json")
    provenance = (
        json.loads(meta.read_text())
        if meta.exists()
        else {"model": "unverified fixture"}
    )
    result = {
        "model": provenance["model"],
        "judge_model": "heuristic-v2",
        "provenance": provenance,
        "weights": weights,
        "results": results,
        "summary": summary(results),
        "heldout_summary": summary([x for x in results if x["split"] == "heldout"]),
        "golden_sha256": hashlib.sha256(Path(a.set).read_bytes()).hexdigest(),
    }
    Path(a.output).write_text(json.dumps(result, indent=2))
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
