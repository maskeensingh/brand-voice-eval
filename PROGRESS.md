# Project Progress — VoiceQA (`brand-voice-eval`)

**Last updated:** 2026-12-22
**Current milestone:** Phase Three complete locally (independent validation, 36-case stress test, multi-reviewer blind calibration workflow, MVP upload hardening, and GTM kit). Phase 1+2 pushed to `origin/main` at commit `684710b`.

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

## Phase Three Completed Tasks

- **Verified Git Push (Phase 1+2):** Audited for secrets/large files/copyright; gitignored third-party excerpt artifacts (`eval/outputs/*_heldout.jsonl`, `archive/2026-12-16_leaked_run/tuned_heldout.json`); committed & pushed `684710b` (`62` files) to `origin/main`. Old 33 GB model folder preserved untouched.
- **Diagnostic Audit (EXP-005):** Proved `lora_tuned`'s `0.765` fact-4gram overlap is input-bullet copying (not target leakage: `vs_ref_4g=0.062`); normalized latency (`2.06×` faster than uncached `base_prompted`, `22%` slower per output token than `base_minimal`); discovered & removed judge schema anchor `4`.
- **Extractive-copying penalty:** Updated `voiceqa/evaluator.py` so verbatim bullet concatenation can no longer score `4.66 / PASS`.
- **36-Case Independent Stress Test (EXP-006):** Built `eval/stress_test/real_world_qa_cases.jsonl` + `voiceqa/qa_eval.py`. Fixed 4 root-cause NLP bugs (negation guard on forbidden claims, substring dedup, HTTP status code guard, prohibited-term inflections), raising `overall_flag_fail` F1 from `0.923 → 0.974` (`FPR = 0.000`) and `unverifiable_claim` FPR from `0.333 → 0.111`.
- **Multi-Reviewer Blind Calibration:** Upgraded `voiceqa/judge.py`, `voiceqa/storage.py` (auto-migrating SQLite columns), `voiceqa/api.py` (`/api/review-pack/{id}` withholding answer key, `/api/calibration/{id}` with inter-rater QWK, disagreement spread `>=2`, per-criterion QWK + bootstrap 95% CIs), and dashboard **Blind Review** tab.
- **MVP Upload Hardening:** Added `POST /api/lint/upload` (512 KB cap, extension allowlist, basename sanitization, section-by-section linting) + dashboard `.md` upload button + Stress Test metrics table.
- **Commercial Validation Kit:** Created [`GTM_KIT.md`](GTM_KIT.md) (ICP, competitor matrix grounded in live web research, 20 public DevTools/Infra SaaS orgs, 15-min discovery script, draft outreach template, 5-min demo script, pilot terms) and [`roi_calculator.py`](roi_calculator.py) (editable assumptions, zero fabricated customer data).

## Phase Four Completed Tasks

- **Phase Three Pushed:** Audited and fast-forward pushed `b9b52cb` (`15` files) to `origin/main`; reproduced 28/28 tests and 36-case stress test; preserved 33 GB model dir untouched.
- **Independent Adversarial Stress Test v2 (`EXP-007`):** Exposed Phase 3 out-of-sample gaps (`factual_contradiction F1=0.000` without `forbidden_claims`, `prompt_injection F1=0.000`, `overall F1=0.667`).
- **Evidence-Grounded Factuality Engine (`voiceqa/factuality.py`):** Added exact `source_quote`, `source_index`, `confidence`, conservative `display_label`, automatic unit-normalized **numerical contradictions**, automatic **feature polarity contradictions**, em-dash-safe negation guards, and non-overclaiming summaries. Raised Stress Test v2 to **`1.000` F1 (`24/24` exact)** with zero regression on Stress Test v1 (`overall F1=0.974`, `FPR=0.000`).
- **Security & Privacy Hardening (`voiceqa/security.py`, `voiceqa/api.py`, `voiceqa/judge.py`):** Prompt-injection detection + XML tag fencing, strict filename/path-traversal guards, `tenant_id` isolation on references and history, CSP/nosniff/DENY headers, zero-content log redaction, and explicit `auth_enabled: false` / `local_only_do_not_expose_publicly` health notice.
- **Customer-Ready Pilot Experience:** Added `POST/GET /api/brands/{slug}/references`, `POST /api/report/export` (`.md` and `.json` downloadable reports), dashboard **Create Brand Profile** form, **Upload Reference** UI, **Export .md / .json** buttons, evidence source quotes on every flagged claim, and second sample brand **[`brands/northstar-api/`](brands/northstar-api/brand.yaml)**.
- **Pilot Playbook ([`PILOT_PLAYBOOK.md`](PILOT_PLAYBOOK.md)):** Reusable onboarding flow, 5-min live demo script, scope/pricing hypotheses, customer feedback form, and empty before-vs-after pilot report template (zero fabricated data).

## Phase Five Completed Tasks

- **Phase Four Pushed:** Audited and fast-forward pushed `b9590c9` (`19` files) to `origin/main`; 35/35 tests green; 33 GB model dir untouched.
- **Unseen Multi-Section Doc Validation (`EXP-008`):** Ran unmodified engine on 4 realistic Markdown docs (9 sections, code blocks, tables) in `5.2–8.2 ms/doc`; caught `7/7` blocking issues and `5/5` unverified claims with `0` false blocking errors; logged honest UX friction in [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md).
- **Security & Deployment Audit:** Documented every control & gap in [`SECURITY_AUDIT.md`](SECURITY_AUDIT.md) (explicit local-only boundary until auth, server-derived `tenant_id`, RBAC, rate limiting, and encrypted storage are added).
- **Commercial Validation Kit (Zero Outreach Sent):**
  - [`CUSTOMER_PROSPECTS.md`](CUSTOMER_PROSPECTS.md): 20 publicly researched DevTools/Infra B2B SaaS companies + 5 tailored draft emails (**not sent**).
  - [`PILOT_PROPOSAL.md`](PILOT_PROPOSAL.md): Concrete 2-week `$2K–$4K` pilot hypothesis with deliverables and go/no-go criteria.
  - [`DEMO_5MIN.md`](DEMO_5MIN.md): Reproducible buyer-friendly 5-minute demo script.
  - [`HUMAN_EVAL_GUIDE.md`](HUMAN_EVAL_GUIDE.md): Streamlined 2-independent-reviewer blind rating process (**pending real human reviewers**).

## Phase Six Completed Tasks

- **Phase Five Pushed:** Audited and fast-forward pushed `2a82b0f` (`13` files) to `origin/main`; 33 GB model dir untouched.
- **UX Defect Fixes (Regression-Tested in `tests/test_phase6.py`):** Span-deduplicated overlapping prohibited terms (`seamlessly` counted once), deduplicated redundant unverifiable substrings & sentence duplicates, prevented `feature_contradiction` from swallowing `zero downtime`, and filtered `missing_tradeoff` noise on factual reference/changelog sections.
- **Minimum-Security Controls (`voiceqa/api.py`, [`MIN_SECURITY_PLAN.md`](MIN_SECURITY_PLAN.md)):** Optional `VOICEQA_API_KEY` constant-time bearer auth, sliding-window per-IP rate limiter (`429` + `Retry-After`), and pre-parse `1 MB` body cap (`413`).
- **Customer Acquisition Kit (Zero Outreach Sent):** [`OUTREACH_TRACKER.md`](OUTREACH_TRACKER.md) + [`OUTREACH_TRACKER.csv`](OUTREACH_TRACKER.csv) covering 10 high-fit orgs with verified public GitHub docs/changelog URLs and short discovery messages (draft only).
- **Customer-Facing Docs:** Upgraded [`PILOT_PROPOSAL.md`](PILOT_PROPOSAL.md) (with scope, negotiable pricing, confidentiality, exclusions, acceptance/termination, and legal-review notice) and added [`INDEPENDENT_EVAL_PROTOCOL.md`](INDEPENDENT_EVAL_PROTOCOL.md) (Tier 1/2/3 evidence rules).

## GTM Mission — First Paying Customer Prep (No Feature Bloat)

- **Phase Six Pushed:** Audited and fast-forward pushed `13a73c9` (`12` files, `41/41` tests green) to `origin/main`; 33 GB model dir untouched.
- **No unnecessary engineering performed.** Verified existing 5-minute demo end-to-end (`DEMO_READINESS_ALL_CHECKS_PASSED`: 3 brands loaded, `BLOCKED` verdict with clean deduplicated hits, `128 MB` vs `64 MB` citation, `4,484`-byte `.md` audit report, `12` blinded review packets without answer key).
- **Unified Sales OS:** Created [`SALES_OS.md`](SALES_OS.md) and expanded [`OUTREACH_TRACKER.csv`](OUTREACH_TRACKER.csv) with top 10 ranked prospects grounded in public evidence (incl. PostHog handbook confirming automated content writer agents on PR merges), LinkedIn DM + cold email drafts (**NOT sent**), 15-min discovery script, pilot decision framework, and honest competitive positioning.
- **External blockers remaining:** Founder lookup/approval of real human buyer profiles, sending outreach, running discovery calls, and completing 2-reviewer blind evaluation (`HUMAN_EVAL_GUIDE.md`).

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
