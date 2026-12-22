# VoiceQA (`brand-voice-eval`)

**Brand Voice QA & Enforcement for B2B SaaS engineering teams** — plus a leakage-gated ML benchmarking & QLoRA evaluation harness.

> **Important integrity notice:** Earlier Dec 13 and Dec 16 Fly.io pilot runs are preserved unmodified under [`archive/`](archive/README.md). The Dec 13 LoRA model failed its quality gate (`2.913 → 2.175`, 20/20 truncated). The Dec 16 run (`2.73 → 3.27`) was **invalidated** after an audit discovered verbatim prompt-to-target leakage (`mean_prompt_target_4gram = 0.9213`, `174/189` exact copies) and mismatched prompts/temperatures. **Do not cite Dec 16 scores or deploy `model-q4_k_m.gguf` (`flyio-pilot-smoke`).**

## What Is Built Now

1. **Leakage & Dataset Validation Pipeline** (`voiceqa/leakage.py`, `voiceqa/dataset.py`)
   - Separates `task`, `facts`, and `reference_response` cleanly.
   - Detects exact prompt-to-target copies, high n-gram/LCS overlap (while **masking declared technical terminology** to avoid false positives), document-group leakage across splits, exact/near-duplicate responses, and optional offline semantic similarity.
   - Primary public demo brand: **[`brands/meridian-cloud/`](brands/meridian-cloud/)** — 100% original synthetic B2B SaaS corpus (`48` rows: `28 train / 8 validation / 12 heldout`, MIT-licensed, zero third-party scraped content).
   - Legacy verified Fly.io citation cards retained metadata-only under [`brands/flyio-reference/`](brands/flyio-reference/) (never used for training).

2. **Brand Voice Linter & Factuality Engine** (`voiceqa/evaluator.py`, `voiceqa/factuality.py`, `voiceqa/judge.py`)
   - Deterministic checks: prohibited marketing terms, throat-clearing/hedges, hype punctuation, unrequested CTAs, length/density, tradeoff markers, copy/plagiarism checks.
   - Factuality checker strictly distinguishes **`supported`**, **`contradicted`**, and **`unverifiable`** claims (numbers, units, versions, compliance assertions, guarantees, forbidden claims).
   - Fact-grounded LLM-as-judge prompt builder + strict JSON parser + blind A/B/C human eval pack generator + calibration metrics (Cohen's κ, quadratic weighted κ, MAE, Spearman ρ). Never claims calibrated until measured against ≥10 human-rated cases.

3. **Fair 3-Way Benchmark & Clean QLoRA Trainer** (`voiceqa/benchmark.py`, `finetune/train_lora_v2.py`)
   - Compares `base_minimal`, `base_prompted` (style guide + **train-only** few-shot examples), and `lora_tuned` (validation-loss-selected checkpoint only) on identical held-out tasks, facts, `temperature=0`, and `seed=42`.
   - Reports absolute scores + **95% bootstrap confidence intervals** + pairwise win/loss/tie counts.
   - Includes `finetune/kaggle_train.py` as a CUDA/PEFT fallback for larger future runs.

4. **Local MVP Product: FastAPI + Dashboard + CLI + GitHub Action**
   - `voiceqa/api.py` + `voiceqa/storage.py` (SQLite, tenant-ready schema) + offline dashboard in `voiceqa/dashboard/`.
   - `voiceqa/cli.py` + [`.github/workflows/voice-qa.yml`](.github/workflows/voice-qa.yml) for Markdown docs and changelog PR checks.
   - CI blocks **only on high-confidence deterministic errors**, never on low-confidence subjective judge scores.

## Quick Start

```bash
# Run all unit & integration tests (no GPU required)
.venv/bin/python -m unittest discover -s tests -v

# Validate Meridian Cloud dataset & leakage gate
.venv/bin/python -m voiceqa.cli validate-dataset --brand meridian-cloud

# Audit legacy Dec 16 dataset (demonstrates leakage detection)
.venv/bin/python -m voiceqa.cli check-leakage finetune/examples.json

# Lint Markdown docs & changelogs (GitHub Actions annotations format)
.venv/bin/python -m voiceqa.cli lint --brand meridian-cloud --format github \
  brands/meridian-cloud/docs/CHANGELOG.md brands/meridian-cloud/docs/tail-sampling.md

# Launch local dashboard + API on http://127.0.0.1:8000
.venv/bin/python -m voiceqa.cli serve
```

### Local MLX Training & Fair 3-Way Benchmark (Apple Silicon)

```bash
# 1. Dry-run leakage gate
.venv/bin/python finetune/train_lora_v2.py --config finetune/config_v2.yaml --dry-run

# 2. Train clean QLoRA (selects best epoch by validation loss only)
.venv/bin/python finetune/train_lora_v2.py --config finetune/config_v2.yaml

# 3. Run fair 3-way held-out benchmark (sequential single-model memory)
.venv/bin/python -m voiceqa.cli benchmark \
  --brand meridian-cloud \
  --adapter finetune/output/lora-meridian-v1 \
  --output-dir eval/benchmarks/meridian-cloud-v1
```

## Key Documents

- [`PROGRESS.md`](PROGRESS.md) — Current milestone, evidence, test results, discovered bugs, next actions.
- [`EXPERIMENTS.md`](EXPERIMENTS.md) — Experimental hypotheses, configs, outcomes, and conclusions.
- [`STRATEGY.md`](STRATEGY.md) — Evidence-based B2B SaaS product strategy, ICP, pricing hypotheses, and discovery questions.
- [`GTM_KIT.md`](GTM_KIT.md) — Target list (20 public DevTools orgs), competitor matrix, discovery script, and outreach draft.
- [`PILOT_PLAYBOOK.md`](PILOT_PLAYBOOK.md) — Customer onboarding, 5-min demo script, feedback form, and before-vs-after pilot report template.
- [`archive/README.md`](archive/README.md) — Preserved historical runs and why Dec 13 / Dec 16 were superseded.
