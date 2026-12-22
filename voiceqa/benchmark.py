"""Fair 3-way benchmark runner with bootstrap uncertainty intervals & blind packs.

Compares:
  1. base_minimal   — base model + minimal task & supplied facts
  2. base_prompted  — base model + style guide + train-only few-shot examples + same facts
  3. lora_tuned     — base model + clean LoRA adapter (selected on validation only)

All conditions run on identical held-out cases with identical decoding settings.
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Callable, Sequence

from .config import LoadedBrand
from .dataset import format_task_prompt, load_jsonl, validate_dataset
from .evaluator import evaluate_draft
from .judge import create_blind_eval_pack
from .providers import InferenceProvider


def bootstrap_ci(
    values: Sequence[float],
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 42,
) -> tuple[float, float]:
    """Non-parametric percentile bootstrap confidence interval for the mean."""
    if not values:
        return (0.0, 0.0)
    if len(values) == 1:
        return (float(values[0]), float(values[0]))
    rng = random.Random(seed)
    n = len(values)
    means = sorted(
        sum(values[rng.randrange(n)] for _ in range(n)) / n
        for _ in range(n_resamples)
    )
    lo_idx = int((alpha / 2.0) * n_resamples)
    hi_idx = min(n_resamples - 1, int((1.0 - alpha / 2.0) * n_resamples))
    return (round(means[lo_idx], 4), round(means[hi_idx], 4))


def summarize_condition(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    if not rows:
        return {}
    overall = [r["eval"]["overall_score"] for r in rows]
    voice = [r["eval"]["voice_score"] for r in rows]
    fact = [r["eval"]["factuality_score"] for r in rows]
    secs = [r["gen"]["seconds"] for r in rows]
    ptok = [r["gen"]["prompt_tokens"] for r in rows]
    otok = [r["gen"]["output_tokens"] for r in rows]
    trunc = sum(1 for r in rows if r["gen"]["truncated"])
    pass_cnt = sum(1 for r in rows if r["eval"]["passed"])
    prohib_cases = sum(1 for r in rows if r["eval"]["prohibited_hits"])
    contra_cases = sum(1 for r in rows if r["eval"]["factuality"]["contradicted_count"] > 0)
    unver_cases = sum(1 for r in rows if r["eval"]["factuality"]["unverifiable_count"] > 0)
    fact_4g = [r["eval"]["copy_check"]["max_fact_4gram_overlap"] for r in rows]
    mean_overall = sum(overall) / len(overall)
    mean_voice = sum(voice) / len(voice)
    mean_fact = sum(fact) / len(fact)

    out: dict[str, Any] = {
        "n": len(rows),
        "overall_mean": round(mean_overall, 4),
        "overall_ci95": list(bootstrap_ci(overall)),
        "voice_mean": round(mean_voice, 4),
        "voice_ci95": list(bootstrap_ci(voice)),
        "factuality_mean": round(mean_fact, 4),
        "factuality_ci95": list(bootstrap_ci(fact)),
        "pass_rate_pct": round(100.0 * pass_cnt / len(rows), 2),
        "pass_count": pass_cnt,
        "cases_with_prohibited_terms": prohib_cases,
        "cases_with_contradictions": contra_cases,
        "cases_with_unverifiable_claims": unver_cases,
        "truncated_count": trunc,
        "mean_fact_4gram": round(sum(fact_4g) / len(fact_4g), 4),
        "max_fact_4gram": round(max(fact_4g), 4),
        "mean_seconds": round(sum(secs) / len(secs), 3),
        "mean_prompt_tokens": round(sum(ptok) / len(ptok), 2),
        "mean_output_tokens": round(sum(otok) / len(otok), 2),
    }

    judge_scores = [
        r["eval"]["judge"]["weighted_score"]
        for r in rows
        if r["eval"].get("judge") and "weighted_score" in r["eval"]["judge"]
    ]
    if judge_scores:
        out["judge_weighted_mean"] = round(sum(judge_scores) / len(judge_scores), 4)
        out["judge_weighted_ci95"] = list(bootstrap_ci(judge_scores))
        out["judge_n"] = len(judge_scores)
        out["judge_calibrated"] = False
    return out


def pairwise_win_loss_tie(
    rows_a: Sequence[dict[str, Any]],
    rows_b: Sequence[dict[str, Any]],
    metric: str = "overall_score",
    tie_eps: float = 0.05,
) -> dict[str, Any]:
    map_a = {r["id"]: r["eval"][metric] for r in rows_a}
    map_b = {r["id"]: r["eval"][metric] for r in rows_b}
    common = sorted(set(map_a) & set(map_b))
    wins_b = sum(1 for cid in common if map_b[cid] - map_a[cid] > tie_eps)
    wins_a = sum(1 for cid in common if map_a[cid] - map_b[cid] > tie_eps)
    ties = len(common) - wins_a - wins_b
    diffs = [map_b[cid] - map_a[cid] for cid in common]
    mean_diff = sum(diffs) / max(len(diffs), 1)
    return {
        "n": len(common),
        "metric": metric,
        "delta_b_minus_a": round(mean_diff, 4),
        "delta_ci95": list(bootstrap_ci(diffs)),
        "b_wins": wins_b,
        "a_wins": wins_a,
        "ties": ties,
    }


def run_benchmark(
    brand: LoadedBrand,
    provider_factory: Callable[[str | None], InferenceProvider],
    output_dir: Path,
    adapter_path: str | None = None,
    split: str = "heldout",
    max_tokens: int = 200,
    temperature: float = 0.0,
    seed: int = 42,
    run_judge: bool = True,
) -> dict[str, Any]:
    """Run fair 3-way (or 2-way if no adapter) benchmark and write artifacts."""
    if not brand.config.dataset_file:
        raise ValueError(f"Brand '{brand.config.slug}' has no dataset configured.")
    dataset_path = brand.brand_dir / brand.config.dataset_file

    validation = validate_dataset(
        dataset_path,
        allowed_terms=brand.config.approved_terms,
        prohibited_terms=brand.config.prohibited_terms,
        use_semantic=False,
    )
    if not validation["passed"]:
        raise ValueError(f"Dataset failed validation gate: {validation['leakage']}")

    all_rows = load_jsonl(dataset_path)
    cases = [r for r in all_rows if r["split"] == split]
    train_refs = [r["reference_response"] for r in all_rows if r["split"] == "train"]
    if not cases:
        raise ValueError(f"No rows found for split '{split}'.")

    minimal_sys = (
        f"You are writing technical copy for {brand.config.name}. "
        "Follow the user's instructions and use only supplied facts."
    )
    strong_sys = brand.style_guide.strip() or minimal_sys

    conditions: list[tuple[str, str | None, str | None]] = [
        ("base_minimal", None, minimal_sys),
        ("base_prompted", None, strong_sys),
    ]
    if adapter_path:
        conditions.append(("lora_tuned", adapter_path, minimal_sys))

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate sequentially (one resident model at a time!)
    generations: dict[str, list[dict[str, Any]]] = {}
    current_adapter: str | None = "__unset__"
    provider: InferenceProvider | None = None

    for cond_name, req_adapter, sys_prompt in conditions:
        if req_adapter != current_adapter:
            if provider is not None:
                provider.close()
            provider = provider_factory(req_adapter)
            current_adapter = req_adapter
        assert provider is not None
        cond_rows: list[dict[str, Any]] = []
        print(f"=== Generating condition: {cond_name} (n={len(cases)}) ===", flush=True)
        for case in cases:
            user_prompt = format_task_prompt(case["task"], case["facts"])
            gen = provider.generate(
                prompt=user_prompt,
                system=sys_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                seed=seed,
            )
            cond_rows.append(
                {
                    "id": case["id"],
                    "category": case.get("category", ""),
                    "task": case["task"],
                    "facts": case["facts"],
                    "forbidden_claims": case.get("forbidden_claims", []),
                    "output": gen.text,
                    "gen": gen.to_meta(),
                }
            )
            print(
                f"  [{cond_name}] {case['id']}: {gen.output_tokens} tok, "
                f"{gen.seconds:.2f}s, trunc={gen.truncated}",
                flush=True,
            )
        generations[cond_name] = cond_rows
        (output_dir / f"{cond_name}_generations.json").write_text(
            json.dumps(cond_rows, indent=2) + "\n", encoding="utf-8"
        )

    # 2. Switch back to base model (no adapter) if running LLM judge
    judge_provider: InferenceProvider | None = None
    if run_judge:
        if current_adapter is not None:
            if provider is not None:
                provider.close()
            provider = provider_factory(None)
            current_adapter = None
        judge_provider = provider
    elif provider is not None:
        provider.close()
        provider = None

    # 3. Evaluate all conditions identically
    evaluated: dict[str, list[dict[str, Any]]] = {}
    for cond_name, cond_rows in generations.items():
        print(f"=== Evaluating condition: {cond_name} ===", flush=True)
        ev_rows: list[dict[str, Any]] = []
        for row in cond_rows:
            ev = evaluate_draft(
                brand=brand,
                draft=row["output"],
                facts=row["facts"],
                task=row["task"],
                forbidden_claims=row["forbidden_claims"],
                reference_corpus=train_refs,
                judge_provider=judge_provider,
                include_rewrite=False,
            )
            ev_rows.append({**row, "eval": ev})
        evaluated[cond_name] = ev_rows
        (output_dir / f"{cond_name}_evaluated.json").write_text(
            json.dumps(ev_rows, indent=2) + "\n", encoding="utf-8"
        )

    if provider is not None:
        provider.close()

    summaries = {k: summarize_condition(v) for k, v in evaluated.items()}
    comparisons: dict[str, Any] = {
        "prompted_vs_minimal": pairwise_win_loss_tie(
            evaluated["base_minimal"], evaluated["base_prompted"]
        )
    }
    if "lora_tuned" in evaluated:
        comparisons["lora_vs_minimal"] = pairwise_win_loss_tie(
            evaluated["base_minimal"], evaluated["lora_tuned"]
        )
        comparisons["lora_vs_prompted"] = pairwise_win_loss_tie(
            evaluated["base_prompted"], evaluated["lora_tuned"]
        )

    # Create blind human-evaluation pack + separate answer key
    outputs_map = {
        cond: {r["id"]: r["output"] for r in rows}
        for cond, rows in evaluated.items()
    }
    packets, answer_key = create_blind_eval_pack(cases, outputs_map, seed=seed)
    (output_dir / "blind_human_eval_pack.json").write_text(
        json.dumps(packets, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "blind_human_eval_key.json").write_text(
        json.dumps(answer_key, indent=2) + "\n", encoding="utf-8"
    )

    result = {
        "brand": brand.config.slug,
        "brand_version": brand.config.version,
        "rubric_version": brand.rubric.version,
        "rubric_sha256": brand.rubric.sha256,
        "dataset_sha256": validation["dataset_sha256"],
        "split": split,
        "settings": {
            "temperature": temperature,
            "seed": seed,
            "max_tokens": max_tokens,
            "same_tasks_and_facts": True,
            "prompted_uses_train_only_few_shot": True,
            "judge_enabled": run_judge,
            "judge_calibrated": False,
        },
        "style_guide_sha256": hashlib.sha256(brand.style_guide.encode("utf-8")).hexdigest(),
        "adapter_path": adapter_path,
        "summaries": summaries,
        "comparisons": comparisons,
    }
    (output_dir / "benchmark_summary.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "benchmark_report.md").write_text(
        render_markdown_report(result, evaluated), encoding="utf-8"
    )
    return result


def render_markdown_report(
    result: dict[str, Any],
    evaluated: dict[str, list[dict[str, Any]]],
) -> str:
    s = result["summaries"]
    c = result["comparisons"]
    lines = [
        f"# Fair Benchmark Report — {result['brand']} ({result['split']} split)",
        "",
        f"- **Dataset SHA256:** `{result['dataset_sha256'][:16]}…`",
        f"- **Rubric v{result['rubric_version']} SHA256:** `{result['rubric_sha256'][:16]}…`",
        f"- **Decoding:** `temperature={result['settings']['temperature']}`, `seed={result['settings']['seed']}`, `max_tokens={result['settings']['max_tokens']}`",
        "- **Leakage gate:** PASSED (identical tasks & facts across all conditions; few-shot examples from `train` only).",
        f"- **Judge calibrated against humans:** `{result['settings']['judge_calibrated']}` (blind packet exported to `blind_human_eval_pack.json`).",
        "",
        "## Summary Results (Absolute Scores + 95% Bootstrap CI)",
        "",
        "| Condition | n | Overall (95% CI) | Voice | Factuality | Pass Rate | Prohib. Terms | Contradict. | Unverifiable | Fact 4-gram | Trunc. | Judge (uncal.) | Avg s/case |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cond, st in s.items():
        j_str = f"{st['judge_weighted_mean']:.2f} ({st['judge_n']})" if "judge_weighted_mean" in st else "—"
        f4_str = f"{st['mean_fact_4gram']:.2f}" if "mean_fact_4gram" in st else "—"
        lines.append(
            f"| `{cond}` | {st['n']} | **{st['overall_mean']:.2f}** [{st['overall_ci95'][0]:.2f}, {st['overall_ci95'][1]:.2f}] | "
            f"{st['voice_mean']:.2f} | {st['factuality_mean']:.2f} | {st['pass_rate_pct']:.1f}% | "
            f"{st['cases_with_prohibited_terms']}/{st['n']} | {st['cases_with_contradictions']}/{st['n']} | "
            f"{st['cases_with_unverifiable_claims']}/{st['n']} | {f4_str} | {st['truncated_count']}/{st['n']} | "
            f"{j_str} | {st['mean_seconds']:.2f} |"
        )
    lines += ["", "## Pairwise Comparisons (Δ = B − A, 95% CI)", ""]
    for label, comp in c.items():
        lines.append(
            f"- **{label}**: Δ = `{comp['delta_b_minus_a']:+.3f}` "
            f"[{comp['delta_ci95'][0]:+.3f}, {comp['delta_ci95'][1]:+.3f}] "
            f"(B wins: {comp['b_wins']}, A wins: {comp['a_wins']}, ties: {comp['ties']})"
        )

    lines += ["", "## Per-Case Breakdown (Overall / Factuality / Judge)", ""]
    conds = list(evaluated.keys())
    header = "| Case | Category | " + " | ".join(f"`{k}`" for k in conds) + " |"
    sep = "|---|---|" + "|".join("---:" for _ in conds) + "|"
    lines += [header, sep]
    by_id = {cond: {r["id"]: r for r in rows} for cond, rows in evaluated.items()}
    for cid in sorted(by_id[conds[0]].keys()):
        cat = by_id[conds[0]][cid]["category"]
        cells = []
        for cond in conds:
            ev = by_id[cond][cid]["eval"]
            jv = ev["judge"]["weighted_score"] if ev.get("judge") and "weighted_score" in ev["judge"] else None
            jtxt = f" / J:{jv:.2f}" if jv is not None else ""
            cells.append(f"{ev['overall_score']:.2f} / F:{ev['factuality_score']:.2f}{jtxt}")
        lines.append(f"| `{cid}` | {cat} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
