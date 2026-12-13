# Brand voice pilot: measured local comparison

Model: `mlx-community/Qwen2.5-7B-Instruct-4bit`. Same prompts, greedy decoding, 1024-token total context. Four held-out cases; fourteen training cases and two validation cases.

| Scope | Baseline mean | Tuned mean | Delta | Baseline pass | Tuned pass |
|---|---:|---:|---:|---:|---:|
| Held-out (decision set) | 2.913 | 2.175 | -0.738 | 0.0% | 0.0% |
| All 20 (includes training; descriptive only) | 3.025 | 2.212 | -0.813 | 15.0% | 0.0% |

Pass threshold: weighted score ≥3.5/5.

**Recommendation: Do not deploy to production.** The held-out gain does not exceed 0.15; collect better original training examples before another tuning run.

Four cases cannot establish generalization. These heuristics count style signals; they do not verify facts, relevance, or brand approval. Training targets are original demonstration paragraphs, so this is a pipeline pilot rather than a production voice model.

| Criterion | Weight | Held-out baseline | Held-out tuned |
|---|---:|---:|---:|
| concision | 30% | 3.00 | 1.00 |
| product_opinion | 25% | 1.00 | 2.00 |
| technical_specificity | 25% | 3.25 | 1.50 |
| anti_fluff | 20% | 4.75 | 5.00 |

| Case | Split | Baseline | Tuned | Delta |
|---|---|---:|---:|---:|
| fly-01 | train | 3.50 | 2.30 | -1.20 |
| fly-02 | train | 2.40 | 2.55 | +0.15 |
| fly-03 | train | 3.45 | 2.05 | -1.40 |
| fly-04 | validation | 3.50 | 2.30 | -1.20 |
| fly-05 | heldout | 3.25 | 2.30 | -0.95 |
| fly-06 | train | 3.40 | 2.30 | -1.10 |
| fly-07 | train | 3.65 | 2.05 | -1.60 |
| fly-08 | train | 3.45 | 2.30 | -1.15 |
| fly-09 | train | 2.70 | 2.55 | -0.15 |
| fly-10 | heldout | 3.45 | 2.05 | -1.40 |
| fly-11 | train | 2.70 | 2.05 | -0.65 |
| fly-12 | train | 3.20 | 2.05 | -1.15 |
| fly-13 | train | 2.45 | 2.05 | -0.40 |
| fly-14 | validation | 3.20 | 2.55 | -0.65 |
| fly-15 | heldout | 2.60 | 2.05 | -0.55 |
| fly-16 | train | 2.55 | 2.05 | -0.50 |
| fly-17 | train | 2.90 | 2.05 | -0.85 |
| fly-18 | train | 2.60 | 2.05 | -0.55 |
| fly-19 | train | 3.20 | 2.30 | -0.90 |
| fly-20 | heldout | 2.35 | 2.30 | -0.05 |

## Measured resource use

| Metric | Baseline | Tuned |
|---|---:|---:|
| Mean seconds per case | 4.82 | 11.18 |
| Mean prompt_tokens per case | 120.35 | 120.35 |
| Mean output_tokens per case | 136.20 | 320.00 |
| Outputs reaching generation cap | 0/20 | 20/20 |

Token-limit outputs require review for incomplete or repetitive text; style scores alone cannot identify all such failures.

Training: 76.3 seconds; peak MLX allocated memory 4.99 GB (excludes other applications and some OS allocations); 6 optimizer updates over three epochs.

Longest training sequence: 209 tokens; configured maximum: 1024. The measured memory figure applies to this dataset, not a full-length stress test.

API and cloud spend: $0. Local electricity and existing hardware are not priced. Prompts are identical, so no prompt-token reduction is claimed. Timings are one run, with no statistical latency claim.

## Deployment package

MLX adapters and reloadable configuration are generated locally. `finetune/quantize.sh` provides an optional fused Q4_K_M export. Ollama runs locally; the vLLM config is for a separately provided Linux CUDA host and is not run by the demo. Export/serving status is documented in README; configs alone do not prove deployment.

## Pilot offer

$4,000 fixed scope, two weeks: agree a rubric and licensed data in days 1–3; baseline and data review in days 4–5; local adaptation in days 6–8; blinded review, report, and deployment handoff in days 9–10. No guaranteed score gain. Production rollout requires client acceptance, factuality review, and rollback checks.

## Serving verification

The exported GGUF passed a local Ollama import and generation smoke test. The temporary localhost server was stopped. This is a runtime compatibility check, not approval of the tuned model's quality. See `demo/serving_smoke.json` and `demo/artifacts.json` for evidence.
