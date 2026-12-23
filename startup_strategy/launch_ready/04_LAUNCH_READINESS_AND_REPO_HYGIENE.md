# Launch-Readiness Checklist & Repository Hygiene Audit

**Date:** 2026-12-23
**Status:** Ready for **first 5 local discovery outreaches** (after your manual LinkedIn URL check + message approval). **NOT** ready for public SaaS hosting or private PII uploads.

---

## 1. Launch-Readiness Checklist

### Product & Demo Readiness
- [x] `40/40` pure-Python tests pass (`unittest`, `1.14s`).
- [x] `1/1` MLX export test passes (`tests/test_export.py`, Metal GPU, `0.017s`).
- [x] FastAPI + SQLite + Dashboard starts cleanly (`voiceqa.cli serve`, `/api/health` verified).
- [x] Meridian Cloud live demo verified end-to-end (`OVERALL 2.01`, `128 MB` → `Contradicted` w/ exact `64 MB` quote, `.md` export `4,523` bytes).
- [x] Real screenshots captured (`assets/voiceqa_dashboard_home.png`, `assets/founder_dashboard.png`).
- [ ] **Known minor engine bug logged (fix ONLY before customer relies on compliance checks!):** On our ad-hoc `northstar-api` test, `"HIPAA certification"` matched a negated fact (`"Northstar does not claim HIPAA certification"`) and returned `"Supported"`, and forbidden-claim `"zero downtime"` cited fact #3 (`HIPAA`) as its `source_quote`. **Avoid** that ad-hoc wording in live demos — use the verified Meridian Cloud demo (`DEMO_5MIN.md`)!
- [ ] **Manual 2-min action:** Record 60s QuickTime backup clip (`Cmd + Shift + 5`).

### Customer Contact Verification
- [x] 5 target companies audited live across **15 HTTP 200 public doc pages** (`01_FIRST_5_CUSTOMER_PACKETS.md`).
- [x] Decision-maker names verified via public websites/handbooks: **Ian Vanagas** (PostHog), **Kalle Westerling** (Chainguard), **Angela Zhou** (Temporal), **Craig Cannon** (Supabase — replaces former Prashant Sridharan!), **Ben Dicken** (PlanetScale).
- [ ] **Manual action before sending:** Confirm live LinkedIn `/in/` profile URLs for all 5 (especially **Ben Dicken**'s current PlanetScale status) and paste into `25_OUTREACH_TRACKER.csv`.

### Audit Report Readiness
- [x] All 5 honest personalized audit summaries drafted — **zero fabricated bugs** (explicitly reported Temporal clean, PostHog `world-class` mild, Chainguard/Supabase compliance tags *unverified-without-facts*, PlanetScale `zero-downtime` ×3 + live AI disclaimer).
- [ ] Keep raw fetched public docs in scratch only — **never** commit third-party copyrighted docs to Git.

### Security & Privacy Limitations (HARD BOUNDARY)
- [x] `auth_enabled: false` default confirmed (`deployment_mode: local_only_do_not_expose_publicly`).
- [x] Zero secrets found in `startup_strategy/`.
- [ ] **DO NOT** host VoiceQA publicly, **DO NOT** accept private/PII/SOC 2-scoped customer files, and **DO NOT** sign data-processing guarantees until `MIN_SECURITY_PLAN.md` (OIDC/SSO, server-derived `tenant_id`, Postgres, TLS, retention/deletion, audit logs) is built and tested.
- [x] Safe pilot path today: **public docs only**, OR customer runs the MIT CLI/GitHub Action inside their **own private runner**.

### Pricing & Payment Collection Requirements
- [x] Pricing reset from `$4,000` → **`$0` 3-doc audit / `$99` diagnostic / `$249` Founding 2-Week Pilot / `$149/mo` Starter SaaS** (all labeled hypotheses!).
- [ ] **Payment collection (only needed AFTER first verbal "yes" on `$249`!):** Verify your India-compatible international receiving rail before invoicing a US/EU customer (e.g., **Wise Business**, **Stripe India** invite/eligibility, **Razorpay International**, or **Payoneer** + simple GST/export invoice if applicable). Do **not** spend money setting up US LLC/Stripe Atlas until at least 1–2 customers confirm willingness to pay!

### Marketing & Video Readiness
- [x] LinkedIn Post #1, X Post #1, Founder bio, Landing page copy, Free-Audit CTA — all claim-checked!
- [x] Real dashboard PNG screenshots ready for LinkedIn + Claude Code Remotion video.
- [ ] Manual action: Install `brew install ffmpeg` + run `19_CLAUDE_VIDEO_IMPLEMENTATION_PROMPT.md` in Claude Code when ready to render MP4s (not required before sending your first 5 outreaches!).

### Customer Onboarding (First Paid Pilot)
- [x] Keep onboarding tiny: `brand.yaml` (10 approved / 10 prohibited terms) + 5–10 non-sensitive release bullets + 3–5 public/approved Markdown docs + Day-5 & Day-10 check-ins.
- [ ] Never request production database creds, API keys, or customer PII.

---

## 2. Repository Hygiene Audit (`startup_strategy/`)

- **Secrets scan:** `0` hits across all files (checked API keys, tokens, private keys, emails — zero invented emails!).
- **Copyright / sensitive data:** Zero scraped third-party blog archives or raw fetched HTML/docs inside `startup_strategy/` (fetched pages live strictly in conversation scratch directory).
- **Large artifacts:** `startup_strategy/assets/` PNGs total `374 KB` (tiny, Git-safe); 33 GB `finetune/output/lora-flyio-qwen25-7b/` untouched outside Git.
- **Unrelated pre-existing repo changes (LEFT UNTOUCHED as instructed):**
  - Modified: `demo/training_metrics.json`, `eval/baseline_outputs.json`, `eval/baseline_outputs.json.meta.json`, `eval/source_verification.json`, `eval/tuned_outputs.json`, `eval/tuned_outputs.json.meta.json`
  - Untracked: `CODEX_PROMPT_v4.md`, `archive/2026-12-16_leaked_run/baseline_heldout.json`, `eval/outputs/baseline_golden.json`, `eval/outputs/tuned_golden.json`, `finetune/regenerate_responses.py`
- **One factual sync note discovered in `startup_strategy/`:**
  - `06_VERIFIED_PROSPECTS.csv` and `25_OUTREACH_TRACKER.csv` still show `Supabase -> pending`! Once you approve updating them, replace `pending` with **Craig Cannon** (Head of DevRel & Marketing) — kept untouched until your approval!
  - `19_CLAUDE_VIDEO_IMPLEMENTATION_PROMPT.md` is synced accurately (verified: `seamlessly`, `unlocks`, `zero downsides`, `128 MB`→`64 MB`, `60%`, `HIPAA certified`).

### Proposed Clean Git Commit (NOT Executed — Awaiting Your Approval)
```bash
git add startup_strategy/
git commit -m "Add YC-aligned startup strategy, founder dashboard, and first-5 launch packets"
```
*(Will NOT stage unrelated `eval/`, `demo/`, `finetune/`, or `archive/` changes, and will NOT push without explicit approval.)*
