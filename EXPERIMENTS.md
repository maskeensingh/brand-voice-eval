# Experiments Log

All claims below reflect verified local runs and archived artifacts. Historical results are preserved unmodified in [`archive/`](archive/README.md).

---

## EXP-001 — Legacy Initial Run (2026-12-13) — **FAILED QUALITY GATE**
- **Location:** `archive/2026-12-13_initial_run/`
- **Setup:** `mlx-community/Qwen2.5-7B-Instruct-4bit` QLoRA on 20 Fly.io metadata-based cases (`14 train / 2 val / 4 heldout`), `max_tokens=320`, `temp=0`.
- **Result:** Held-out heuristic mean **fell** from `2.9125` → `2.175`; **20/20** tuned generations reached the 320-token cap with repetition and contradictory recommendations.
- **Note:** Local GGUF (`model-q4_k_m.gguf`) and Ollama model `flyio-pilot-smoke` came from this failed run (runtime compatibility smoke test only, **do not deploy**).

---

## EXP-002 — Legacy Scraped-Blog Retrain (2026-12-16) — **INVALIDATED (DATA LEAKAGE)**
- **Location:** `archive/2026-12-16_leaked_run/`
- **Reported at the time:** `2.73 → 3.27 (+0.54)` on 20 held-out cases; val loss collapsed to `0.0181`.
- **Independent Audit (`voiceqa.cli check-leakage finetune/examples.json`):**
  - `189` examples checked → **`185` errors** (`174` `exact_copy`, `9` `cross_split_dup`, `2` `duplicate_response`).
  - `mean_prompt_target_4gram = 0.9213` (max `1.000`).
  - Root cause: `finetune/extract_training_pairs.py` pasted `paragraphs[0]` verbatim into `Source notes:` inside the user prompt.
  - Comparison was also confounded: baseline ran at `temperature=0` (`81.75` avg prompt tokens, no `Source notes:`), while tuned ran at `temperature=0.7` (`150.65` avg prompt tokens, containing the target answer).
- **Decision:** Invalidated and archived. Do not cite `2.73 → 3.27`.

---

## EXP-003 — Clean Leak-Free QLoRA on Meridian Cloud (2026-12-22) — **COMPLETE**
- **Hypothesis:** Training on a clean, original, leak-free corpus (`task` separated from `facts`, distinct `doc_group` per split) yields realistic validation loss behavior and prevents verbatim prompt copying.
- **Config:** [`finetune/config_v2.yaml`](finetune/config_v2.yaml) (`rank=16`, `alpha=32`, `layers=16`, `lr=1e-4`, `grad_accum=4`, `epochs=3`, `seed=42`, `output=finetune/output/lora-meridian-v1`).
- **Dataset:** [`brands/meridian-cloud/dataset/examples.jsonl`](brands/meridian-cloud/dataset/examples.jsonl) (`sha256: 68200e0ac176558a…`, `28 train / 8 val / 12 heldout`, `mean_prompt_target_4gram=0.0419`, `0` leakage errors).
- **Measured Losses (no held-out peeking):**
  - `epoch=0 (base)`: `val_loss = 4.2090`
  - `epoch=1`: `train_loss = 3.1634`, `val_loss = 2.6171`
  - `epoch=2`: `train_loss = 2.0813`, `val_loss = 2.3559` (**selected checkpoint**)
  - `epoch=3`: `train_loss = 1.3630`, `val_loss = 2.7263` (rejected — overfitting)
- **Resources:** `182.3s` wall time on M3 Pro 18 GB, `peak_memory_gb = 5.11 GB`, `21` optimizer updates, `128` finite adapter tensors (`sha256: d6271c20f94d0744…`).
- **Conclusion:** Validation-only checkpoint selection caught overfitting at epoch 3 cleanly. Ready for held-out comparison.

---

## EXP-004 — Fair 3-Way Held-Out Benchmark + LLM Judge (2026-12-22) — **COMPLETE**
- **Hypothesis:** Under identical held-out tasks, supplied facts, and decoding (`temperature=0`, `seed=42`, `max_tokens=200`), does clean LoRA (`epoch 2`) outperform strong prompting (`style_guide.md` + 3 train-only few-shot examples)?
- **Artifacts:** [`eval/benchmarks/meridian-cloud-v1/`](eval/benchmarks/meridian-cloud-v1/) (includes `blind_human_eval_pack.json` and separate `blind_human_eval_key.json`).

| Condition | n | Overall (95% CI) | Voice | Factuality | Pass % | Prohib. | Contrad. | Unverif. | Fact 4-gram | Trunc. | Judge (uncal., n=12) | Prompt Tok | Avg s/case |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `base_minimal` | 12 | 4.33 [3.95, 4.65] | 4.26 | 4.56 | 75.0% | 2/12 | 0/12 | 3/12 | 0.176 | 3/12 | 4.00 [4.00, 4.00] | 149.2 | 4.70 |
| `base_prompted` | 12 | **4.66** [4.53, 4.80] | **4.64** | **5.00** | **100.0%** | 0/12 | 0/12 | 0/12 | **0.290** | 0/12 | 4.08 [4.00, 4.25] | 948.2 | 5.20 |
| `lora_tuned` (ep 2) | 12 | **4.66** [4.54, 4.78] | 4.60 | **5.00** | **100.0%** | 0/12 | 0/12 | 0/12 | **0.765** (max 1.00) | 0/12 | 4.25 [4.00, 4.50] | **149.2** | **2.54** |

- **Pairwise (Δ = B − A, 95% bootstrap CI):**
  - `prompted_vs_minimal`: `+0.334 [-0.009, +0.732]` (B wins: 6, A wins: 2, ties: 4)
  - `lora_vs_minimal`: `+0.332 [+0.009, +0.675]` (B wins: 5, A wins: 2, ties: 5)
  - `lora_vs_prompted`: `-0.002 [-0.156, +0.131]` (B wins: 3, A wins: 2, ties: 7)
- **Key Findings:**
  1. **LoRA did NOT beat strong prompting on quality** — both hit `4.66` overall and `5.00` deterministic factuality.
  2. **Extractive fact-copying collapse in LoRA:** On only 28 training pairs, `lora_tuned` achieved efficiency (`6.36×` fewer prompt tokens, `2.05×` faster) primarily by learning to **rephrase/copy supplied fact bullets closely** (`mean_fact_4gram = 0.765` vs `0.290` for `base_prompted`, hitting `1.00` on 4/12 held-out items). **Do not deploy as a creative brand-voice model without more diverse training data (150–300+ original examples) and blind human evaluation.**
  3. **Judge schema fix:** Initial run returned `4/12` valid JSON because Qwen2.5-7B emitted string digits (`"4"`). After updating `voiceqa/judge.py`, valid JSON rose to **`12/12` across all 3 conditions (36/36)**.
  4. **Same-family 7B judge shows severe central-tendency bias:** Uncalibrated Qwen2.5-7B-judge scored **all 12 `base_minimal` outputs identically (`4.00 [4.00, 4.00]`)** despite 2 prohibited-term hits, 3 unverifiable claims, and 3 truncations. This empirically confirms why deterministic rules + factuality checks must handle CI blocking, and why judge calibration against blinded humans (QWK ≥ 0.70) is mandatory.

### Next Experiment (EXP-005, Not Yet Run)
- Collect blind human ratings on `eval/benchmarks/meridian-cloud-v1/blind_human_eval_pack.json` and measure QWK vs deterministic rules and vs Qwen judge (and optionally a stronger external judge with user API approval).
- Test whether expanding Meridian Cloud from 28 → 150+ diverse training pairs (with varied sentence structures and multi-paragraph synthesis) eliminates extractive copying (`mean_fact_4gram < 0.35`) while keeping `6×` prompt-token efficiency.
