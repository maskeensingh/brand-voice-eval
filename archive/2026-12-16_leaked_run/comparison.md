# Brand voice pilot: measured local comparison

Model: `mlx-community/Qwen2.5-7B-Instruct-4bit + LoRA (fly.io voice, epoch 3)`. Same prompts, greedy decoding, 1024-token total context. Four held-out cases; fourteen training cases and two validation cases.

| Scope | Baseline mean | Tuned mean | Delta | Baseline pass | Tuned pass |
|---|---:|---:|---:|---:|---:|
| Held-out (decision set) | 2.730 | 3.267 | +0.538 | 0.0% | 35.0% |
| All 20 (includes training; descriptive only) | 2.730 | 3.267 | +0.538 | 0.0% | 35.0% |

Pass threshold: weighted score ≥3.5/5.

**Recommendation: Do not deploy to production.** The held-out gain exceeds 0.15, so proceed to a larger blinded human review.

Four cases cannot establish generalization. These heuristics count style signals; they do not verify facts, relevance, or brand approval. Training targets are original demonstration paragraphs, so this is a pipeline pilot rather than a production voice model.

| Criterion | Weight | Held-out baseline | Held-out tuned |
|---|---:|---:|---:|
| concision | 30% | 3.50 | 4.85 |
| product_opinion | 25% | 1.25 | 1.65 |
| technical_specificity | 25% | 1.75 | 1.60 |
| anti_fluff | 20% | 4.65 | 5.00 |

| Case | Split | Baseline | Tuned | Delta |
|---|---|---:|---:|---:|
| fly-170 | heldout | 2.65 | 3.50 | +0.85 |
| fly-171 | heldout | 3.05 | 3.50 | +0.45 |
| fly-172 | heldout | 2.70 | 3.50 | +0.80 |
| fly-173 | heldout | 2.60 | 3.00 | +0.40 |
| fly-174 | heldout | 2.40 | 3.25 | +0.85 |
| fly-175 | heldout | 2.95 | 3.75 | +0.80 |
| fly-176 | heldout | 2.85 | 3.75 | +0.90 |
| fly-177 | heldout | 3.25 | 3.25 | +0.00 |
| fly-178 | heldout | 2.20 | 3.00 | +0.80 |
| fly-179 | heldout | 2.70 | 3.25 | +0.55 |
| fly-180 | heldout | 2.90 | 3.00 | +0.10 |
| fly-181 | heldout | 2.65 | 3.25 | +0.60 |
| fly-182 | heldout | 2.75 | 3.25 | +0.50 |
| fly-183 | heldout | 2.90 | 3.00 | +0.10 |
| fly-184 | heldout | 2.65 | 3.25 | +0.60 |
| fly-185 | heldout | 2.75 | 2.35 | -0.40 |
| fly-186 | heldout | 2.35 | 3.00 | +0.65 |
| fly-187 | heldout | 3.05 | 4.00 | +0.95 |
| fly-188 | heldout | 2.75 | 3.50 | +0.75 |
| fly-189 | heldout | 2.50 | 3.00 | +0.50 |

## Measured resource use

| Metric | Baseline | Tuned |
|---|---:|---:|
| Mean seconds per case | 4.49 | 2.58 |
| Mean prompt_tokens per case | 81.75 | 150.65 |
| Mean output_tokens per case | 130.20 | 59.60 |
| Outputs reaching generation cap | 0/20 | 0/20 |

Token-limit outputs require review for incomplete or repetitive text; style scores alone cannot identify all such failures.

Training: 875.6 seconds; peak MLX allocated memory 5.16 GB (excludes other applications and some OS allocations); 57 optimizer updates over three epochs.

Longest training sequence: 302 tokens; configured maximum: 1024. The measured memory figure applies to this dataset, not a full-length stress test.

API and cloud spend: $0. Local electricity and existing hardware are not priced. Prompts are identical, so no prompt-token reduction is claimed. Timings are one run, with no statistical latency claim.

## Deployment package

MLX adapters and reloadable configuration are generated locally. `finetune/quantize.sh` provides an optional fused Q4_K_M export. Ollama runs locally; the vLLM config is for a separately provided Linux CUDA host and is not run by the demo. Export/serving status is documented in README; configs alone do not prove deployment.

## Pilot offer

$4,000 fixed scope, two weeks: agree a rubric and licensed data in days 1–3; baseline and data review in days 4–5; local adaptation in days 6–8; blinded review, report, and deployment handoff in days 9–10. No guaranteed score gain. Production rollout requires client acceptance, factuality review, and rollback checks.

## Serving verification

The exported GGUF passed a local Ollama import and generation smoke test. The temporary localhost server was stopped. This is a runtime compatibility check, not approval of the tuned model's quality. See `demo/serving_smoke.json` and `demo/artifacts.json` for evidence.
