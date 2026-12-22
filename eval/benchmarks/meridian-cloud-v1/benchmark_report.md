# Fair Benchmark Report — meridian-cloud (heldout split)

- **Dataset SHA256:** `68200e0ac176558a…`
- **Rubric v2.0 SHA256:** `5a99617f4d16b552…`
- **Decoding:** `temperature=0.0`, `seed=42`, `max_tokens=200`
- **Leakage gate:** PASSED (identical tasks & facts across all conditions; few-shot examples from `train` only).
- **Judge calibrated against humans:** `False` (blind packet exported to `blind_human_eval_pack.json`).

## Summary Results (Absolute Scores + 95% Bootstrap CI)

| Condition | n | Overall (95% CI) | Voice | Factuality | Pass Rate | Prohib. Terms | Contradict. | Unverifiable | Fact 4-gram | Trunc. | Judge (uncal.) | Avg s/case |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `base_minimal` | 12 | **4.33** [3.95, 4.65] | 4.26 | 4.56 | 75.0% | 2/12 | 0/12 | 3/12 | 0.18 | 3/12 | 4.00 (12) | 4.70 |
| `base_prompted` | 12 | **4.66** [4.53, 4.80] | 4.64 | 5.00 | 100.0% | 0/12 | 0/12 | 0/12 | 0.29 | 0/12 | 4.08 (12) | 5.20 |
| `lora_tuned` | 12 | **4.66** [4.54, 4.78] | 4.60 | 5.00 | 100.0% | 0/12 | 0/12 | 0/12 | 0.77 | 0/12 | 4.25 (12) | 2.54 |

## Pairwise Comparisons (Δ = B − A, 95% CI)

- **prompted_vs_minimal**: Δ = `+0.334` [-0.009, +0.732] (B wins: 6, A wins: 2, ties: 4)
- **lora_vs_minimal**: Δ = `+0.332` [+0.009, +0.675] (B wins: 5, A wins: 2, ties: 5)
- **lora_vs_prompted**: Δ = `-0.002` [-0.156, +0.131] (B wins: 3, A wins: 2, ties: 7)

## Per-Case Breakdown (Overall / Factuality / Judge)

| Case | Category | `base_minimal` | `base_prompted` | `lora_tuned` |
|---|---|---:|---:|---:|
| `mc-37` | blog_paragraph | 5.00 / F:5.00 / J:4.00 | 4.47 / F:5.00 / J:4.00 | 4.47 / F:5.00 / J:4.00 |
| `mc-38` | changelog | 4.47 / F:5.00 / J:4.00 | 4.47 / F:5.00 / J:4.00 | 4.47 / F:5.00 / J:4.00 |
| `mc-39` | blog_paragraph | 4.64 / F:5.00 / J:4.00 | 4.60 / F:5.00 / J:4.00 | 4.60 / F:5.00 / J:4.00 |
| `mc-40` | postmortem | 4.75 / F:5.00 / J:4.00 | 4.35 / F:5.00 / J:4.00 | 4.75 / F:5.00 / J:5.00 |
| `mc-41` | api_docs | 4.06 / F:4.25 / J:4.00 | 4.33 / F:5.00 / J:4.00 | 4.60 / F:5.00 / J:4.00 |
| `mc-42` | migration_note | 2.91 / F:2.00 / J:4.00 | 4.75 / F:5.00 / J:5.00 | 4.35 / F:5.00 / J:5.00 |
| `mc-43` | changelog | 4.47 / F:5.00 / J:4.00 | 4.88 / F:5.00 / J:4.00 | 4.33 / F:5.00 / J:4.00 |
| `mc-44` | postmortem | 4.00 / F:5.00 / J:4.00 | 5.00 / F:5.00 / J:4.00 | 5.00 / F:5.00 / J:4.00 |
| `mc-45` | migration_note | 3.48 / F:3.50 / J:4.00 | 4.47 / F:5.00 / J:4.00 | 4.72 / F:5.00 / J:4.00 |
| `mc-46` | blog_paragraph | 4.88 / F:5.00 / J:4.00 | 4.88 / F:5.00 / J:4.00 | 4.88 / F:5.00 / J:4.00 |
| `mc-47` | api_docs | 4.28 / F:5.00 / J:4.00 | 4.75 / F:5.00 / J:4.00 | 4.75 / F:5.00 / J:4.00 |
| `mc-48` | blog_paragraph | 5.00 / F:5.00 / J:4.00 | 5.00 / F:5.00 / J:4.00 | 5.00 / F:5.00 / J:5.00 |
