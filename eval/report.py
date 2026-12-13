import argparse, json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--baseline", required=True)
    p.add_argument("--tuned", required=True)
    p.add_argument("--output", default="demo/comparison.md")
    a = p.parse_args()
    b = json.loads(Path(a.baseline).read_text())
    t = json.loads(Path(a.tuned).read_text())
    br = {x["case_id"]: x for x in b["results"]}
    tr = {x["case_id"]: x for x in t["results"]}
    assert br.keys() == tr.keys() and b["golden_sha256"] == t["golden_sha256"]
    assert b["provenance"]["examples_sha256"] == t["provenance"]["examples_sha256"]
    h = b["heldout_summary"]
    j = t["heldout_summary"]
    delta = j["mean_score"] - h["mean_score"]
    lines = [
        "# Brand voice pilot: measured local comparison",
        "",
        f"Model: `{t['model']}`. Same prompts, greedy decoding, 1024-token total context. Four held-out cases; fourteen training cases and two validation cases.",
        "",
        "| Scope | Baseline mean | Tuned mean | Delta | Baseline pass | Tuned pass |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for label, key in [
        ("Held-out (decision set)", "heldout_summary"),
        ("All 20 (includes training; descriptive only)", "summary"),
    ]:
        x, y = b[key], t[key]
        lines.append(
            f"| {label} | {x['mean_score']:.3f} | {y['mean_score']:.3f} | {y['mean_score']-x['mean_score']:+.3f} | {x['pass_rate']:.1f}% | {y['pass_rate']:.1f}% |"
        )
    lines += [
        "",
        "Pass threshold: weighted score ≥3.5/5.",
        "",
        "**Recommendation: Do not deploy to production.** "
        + (
            "The held-out gain exceeds 0.15, so proceed to a larger blinded human review."
            if delta > 0.15
            else "The held-out gain does not exceed 0.15; collect better original training examples before another tuning run."
        ),
        "",
        "Four cases cannot establish generalization. These heuristics count style signals; they do not verify facts, relevance, or brand approval. Training targets are original demonstration paragraphs, so this is a pipeline pilot rather than a production voice model.",
        "",
        "| Criterion | Weight | Held-out baseline | Held-out tuned |",
        "|---|---:|---:|---:|",
    ]
    for k, w in b["weights"].items():
        lines.append(
            f"| {k} | {w:.0%} | {h['per_criterion'][k]:.2f} | {j['per_criterion'][k]:.2f} |"
        )
    lines += [
        "",
        "| Case | Split | Baseline | Tuned | Delta |",
        "|---|---|---:|---:|---:|",
    ]
    for k, x in br.items():
        y = tr[k]
        lines.append(
            f"| {k} | {x['split']} | {x['weighted_score']:.2f} | {y['weighted_score']:.2f} | {y['weighted_score']-x['weighted_score']:+.2f} |"
        )
    lines += [
        "",
        "## Measured resource use",
        "",
        "| Metric | Baseline | Tuned |",
        "|---|---:|---:|",
    ]
    for field in ["seconds", "prompt_tokens", "output_tokens"]:
        vals = [sum(r[field] for r in z["provenance"]["runs"]) / 20 for z in [b, t]]
        lines.append(f"| Mean {field} per case | {vals[0]:.2f} | {vals[1]:.2f} |")
    caps = [
        sum(bool(r.get("truncated")) for r in z["provenance"]["runs"]) for z in [b, t]
    ]
    lines.append(f"| Outputs reaching generation cap | {caps[0]}/20 | {caps[1]}/20 |")
    lines += [
        "",
        "Token-limit outputs require review for incomplete or repetitive text; style scores alone cannot identify all such failures.",
    ]
    metrics = json.loads(Path("demo/training_metrics.json").read_text())
    lines += [
        "",
        f"Training: {metrics['seconds']:.1f} seconds; peak MLX allocated memory {metrics['peak_memory_gb']:.2f} GB (excludes other applications and some OS allocations); {metrics['optimizer_updates']} optimizer updates over three epochs.",
        "",
        f"Longest training sequence: {metrics['max_train_sequence_tokens']} tokens; configured maximum: 1024. The measured memory figure applies to this dataset, not a full-length stress test.",
        "",
        "API and cloud spend: $0. Local electricity and existing hardware are not priced. Prompts are identical, so no prompt-token reduction is claimed. Timings are one run, with no statistical latency claim.",
        "",
        "## Deployment package",
        "",
        "MLX adapters and reloadable configuration are generated locally. `finetune/quantize.sh` provides an optional fused Q4_K_M export. Ollama runs locally; the vLLM config is for a separately provided Linux CUDA host and is not run by the demo. Export/serving status is documented in README; configs alone do not prove deployment.",
        "",
        "## Pilot offer",
        "",
        "$4,000 fixed scope, two weeks: agree a rubric and licensed data in days 1–3; baseline and data review in days 4–5; local adaptation in days 6–8; blinded review, report, and deployment handoff in days 9–10. No guaranteed score gain. Production rollout requires client acceptance, factuality review, and rollback checks.",
    ]
    smoke_path = Path("demo/serving_smoke.json")
    if smoke_path.exists():
        smoke = json.loads(smoke_path.read_text())
        if smoke.get("load_and_generate_passed"):
            lines += [
                "",
                "## Serving verification",
                "",
                "The exported GGUF passed a local Ollama import and generation smoke test. The temporary localhost server was stopped. This is a runtime compatibility check, not approval of the tuned model's quality. See `demo/serving_smoke.json` and `demo/artifacts.json` for evidence.",
            ]
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
