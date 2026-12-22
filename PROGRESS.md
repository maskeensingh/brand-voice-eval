# Project Progress — VoiceQA (`brand-voice-eval`)

**Last updated:** 2026-12-22
**Current milestone:** Technical Integrity Rebuild (Phase 1) + Brand Voice QA MVP (Phase 2) complete locally.

---

## Completed Tasks

- **Repository & Environment Audit**
  - Verified M3 Pro 18 GB unified memory, Python 3.11.5 (`.venv`), `mlx 0.32.5`, `mlx-lm 0.31.3`, cached `Qwen2.5-7B-Instruct-4bit`, `12 GiB` free disk (avoided 30 GB FP16/GGUF exports).
  - Archived Dec 13 (failed) and Dec 16 (leaked/invalidated) runs unmodified to [`archive/`](archive/README.md).
  - Added `finetune/scraped/` and SQLite DB files to `.gitignore` so copyrighted scraped text is never accidentally committed.
- **Leakage Detection & Clean Dataset Pipeline**
  - Built [`voiceqa/leakage.py`](voiceqa/leakage.py) (masks approved technical terminology to avoid false positives; catches exact copies, n-gram/LCS leakage, doc-group leakage, near-duplicates, optional offline semantic check).
  - Audited legacy Dec 16 `finetune/examples.json`: confirmed **185 errors (`174` exact copies, `9` cross-split dups, `2` duplicate responses), `mean_prompt_target_4gram = 0.9213`**.
  - Built [`voiceqa/dataset.py`](voiceqa/dataset.py) (schema, license/provenance gate, quality gate, SHA256 manifests).
  - Authored 100% original synthetic B2B SaaS brand **[`brands/meridian-cloud/`](brands/meridian-cloud/)** (`48` clean examples: `28 train / 8 val / 12 heldout`, `mean_prompt_target_4gram = 0.0419`, `0` errors, MIT-licensed).
  - Preserved legacy Fly.io metadata cards under `brands/flyio-reference/` (non-training reference only).
- **Evaluation Engine & Calibration Harness**
  - Built [`voiceqa/factuality.py`](voiceqa/factuality.py) separating `supported`, `contradicted`, and `unverifiable` claims (including compliance claims even when no facts file is supplied).
  - Built [`voiceqa/evaluator.py`](voiceqa/evaluator.py) combining deterministic brand rules, factuality, copy/plagiarism checks, optional LLM judge, and rewrite support.
  - Built [`voiceqa/judge.py`](voiceqa/judge.py) with fact-grounded LLM-as-judge, strict JSON parsing, blind A/B/C eval pack creation, and calibration stats (Cohen's κ, QWK, MAE, Spearman ρ).
  - Built [`voiceqa/providers.py`](voiceqa/providers.py) (MLX, Ollama, OpenAI-compatible, deterministic rule rewriter).
- **Clean Retraining & Fair 3-Way Benchmark**
  - Built [`finetune/train_lora_v2.py`](finetune/train_lora_v2.py) (enforces dataset/leakage gate before training, selects best epoch by **validation loss only**, saves finite-checked adapters).
  - Added [`finetune/kaggle_train.py`](finetune/kaggle_train.py) CUDA/PEFT fallback script for future larger runs.
  - Trained `lora-meridian-v1` (3 epochs in `182.3s`, `5.11 GB` peak MLX RAM; **selected epoch 2** `val_loss=2.3559`, rejected overfitted epoch 3 `2.7263`).
  - Ran fair 3-way held-out benchmark ([`eval/benchmarks/meridian-cloud-v1/`](eval/benchmarks/meridian-cloud-v1/)):
    - `base_minimal`: `4.33 [3.95, 4.65]`, fact `4.56`, pass `75.0%`, `3/12` truncated, `mean_fact_4gram=0.176`, judge `4.00` (uncal., n=12).
    - `base_prompted`: **`4.66 [4.53, 4.80]`**, fact **`5.00`**, pass **`100.0%`**, `0/12` truncated, `mean_fact_4gram=0.290`, judge `4.08` (uncal., n=12).
    - `lora_tuned`: **`4.66 [4.54, 4.78]`**, fact **`5.00`**, pass **`100.0%`**, `0/12` truncated, **`mean_fact_4gram=0.765`**, judge `4.25` (uncal., n=12), `6.36×` fewer prompt tokens, `2.05×` faster.
- **Brand Voice QA MVP Product**
  - Built [`voiceqa/api.py`](voiceqa/api.py) + [`voiceqa/storage.py`](voiceqa/storage.py) (SQLite, tenant-ready `tenant_id` columns) + offline dashboard in [`voiceqa/dashboard/`](voiceqa/dashboard/).
  - Built [`voiceqa/cli.py`](voiceqa/cli.py) + [`.github/workflows/voice-qa.yml`](.github/workflows/voice-qa.yml) (Markdown & changelog PR linter; blocks **only** on high-confidence deterministic errors).
  - Updated [`README.md`](README.md), wrote [`STRATEGY.md`](STRATEGY.md) and [`EXPERIMENTS.md`](EXPERIMENTS.md).

## Bugs Found & Fixed During This Rebuild

1. **Dec 16 verbatim prompt-to-target leakage** (`finetune/extract_training_pairs.py`) — diagnosed, proved (`174/189` exact copies), archived, replaced with structured leak-free schema.
2. **Regex `%` word-boundary bug** (`voiceqa/factuality.py`) — `40%\b` failed to match; switched to `(?![A-Za-z0-9])`.
3. **FastAPI 0.104 + Starlette 0.47 Middleware 3-tuple mismatch** (`voiceqa/api.py`) — added `_CompatFastAPI` wrapper so API & `TestClient` run cleanly without mutating user venv.
4. **Duplicate claim findings across categories** (`voiceqa/factuality.py`) — deduplicated by normalized claim text.
5. **LLM judge string-digit JSON rejection** (`voiceqa/judge.py`) — jumped valid judge JSON from `4/12` (33%) to `12/12` (100%) across all 3 conditions.
6. **Lowercase CLI term capitalization in deterministic rewriter** (`voiceqa/providers.py`) — preserved `mctl`, `eBPF`, `systemd`, etc.

## Failed / Rejected Decisions

- **`lora-meridian-v1` epoch 3 checkpoint** — rejected automatically (`val_loss` worsened `2.3559 → 2.7263`).
- **`lora-meridian-v1` deployment as production voice model** — **NOT approved**: tied strong prompting (`4.66` vs `4.66`) while heavily copying supplied fact bullets (`mean_fact_4gram = 0.765` vs `0.290`).
- **Uncalibrated Qwen2.5-7B-judge as sole scorer** — **NOT approved**: gave `4.00 [4.00, 4.00]` on every `base_minimal` output despite real errors/truncations.
- **GGUF / `flyio-pilot-smoke`** — remains from failed Dec 13 run; **do not deploy**.

## Pending Tasks / Next Highest-Priority Action

1. **Human eval & judge calibration (highest priority):** Have 1–2 human reviewers rate `eval/benchmarks/meridian-cloud-v1/blind_human_eval_pack.json`, submit ratings via `/api/ratings`, and measure actual Cohen's κ / QWK via `/api/calibrate` (no calibration claim until measured!).
2. **Customer discovery (10–15 calls):** Test [`STRATEGY.md`](STRATEGY.md) hypotheses with DevRel / Docs Leads before building SaaS auth, billing, or Postgres.
3. **Expand clean training corpus (optional ML path):** Only if customers demand private/low-token local models, expand Meridian/customer corpus to 150–300+ diverse synthesis examples and verify `mean_fact_4gram < 0.35`.
4. **Git hygiene (needs user confirmation):** Decide whether to commit the rebuilt tree and push, and whether to delete the old 33 GB `finetune/output/lora-flyio-qwen25-7b/` artifacts to reclaim disk space.
5. **External LLM judge / rewriter (optional, needs API key & user approval):** Configure `OpenAICompatibleProvider` to compare a stronger judge against Qwen2.5-7B-judge on human-rated cases.

## Architectural Decisions

- **SQLite with `tenant_id` columns** over Postgres for MVP (zero ops, trivial future migration).
- **Offline vanilla HTML/CSS/JS dashboard** over React/Vite build chain (zero npm vulnerabilities, zero CDN dependency, instant `voiceqa serve`).
- **Synthetic MIT-licensed brand (`meridian-cloud`)** for public demos to eliminate third-party copyright/trademark risk.
- **CI never blocks on low-confidence subjective judge scores** to prevent developer alert fatigue and PR block noise.
