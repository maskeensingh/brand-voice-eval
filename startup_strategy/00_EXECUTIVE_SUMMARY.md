# 00 — Executive Summary

**Company / Working Name:** **VoiceQA** (`brand-voice-eval` repo)
**Date:** 2026-12-23
**Status:** Working local MVP (`41/41` automated tests passing, `6d6e556` pushed to `origin/main`). **Zero paying customers, zero completed external pilots, zero live revenue, zero human-calibrated judge scores.**

---

## What We Are Actually Building
An **evidence-grounded AI quality-control & intelligence ownership workflow** for technical B2B SaaS teams — starting with **Markdown documentation, changelogs, release notes, and technical content PRs**.

We are **not** selling a fine-tuned 7B model as a consulting gig. We are building the layer that turns company knowledge, style rules, and release specs into:
1. **Deterministic brand & policy gates** (zero hype buzzwords, zero unverified compliance claims).
2. **Fact-grounded contradiction checks** (with exact source quotes — catching `128 MB` vs `64 MB`, `"supports X"` vs `"does not support X"`, em-dash negations).
3. **Versioned, customer-owned evaluation suites, feedback datasets, and optional LoRA adapters** — portable across Claude, GPT, Gemini, or local open-weight models.

## Honest Audit of `~/brand-voice-eval`
| Category | What Is Actually True Today |
|---|---|
| **Implemented & tested (`41/41`)** | `voiceqa/` package (`config`, `leakage`, `dataset`, `factuality`, `evaluator`, `judge`, `providers`, `storage`, `security`, `report_export`, `api`, `cli`, `benchmark`), FastAPI + SQLite (local-only), offline dashboard, GitHub Actions PR workflow, 48-row original MIT dataset (`meridian-cloud`), 2nd sample brand (`northstar-api`), 60 synthetic stress-test cases (`v1`+`v2`), clean QLoRA trainer (`train_lora_v2.py`), CUDA fallback (`kaggle_train.py`). |
| **Implemented, NOT independently validated** | 4 unseen synthetic Markdown docs (`VALIDATION_REPORT.md`: `7/7` blocking, `5/5` unverified in `5.2–8.2 ms`), LLM-as-judge (`judge.py` — **uncalibrated** pending 2 real human reviewers), multi-reviewer calibration UI, optional bearer auth (`VOICEQA_API_KEY`) & in-memory rate limiter. |
| **Experimental** | `lora-meridian-v1` (epoch 2): tied strong prompting (`4.66` vs `4.66`) on held-out quality while copying supplied fact bullets heavily (`mean_fact_4gram = 0.765` vs `0.290`). **Not approved for production voice deployment.** |
| **Planned (NOT built)** | Public multi-tenant hosting (OIDC/SSO, server-derived `tenant_id`, RBAC, Postgres, TLS), automated feedback→retrain loop UI, Slack/Linear spec ingestion, production customer case studies. |
| **Invalidated / Superseded (DO NOT cite!)** | Dec 13 Fly.io run (`2.913 → 2.175`, 20/20 truncated; `model-q4_k_m.gguf` / `flyio-pilot-smoke` smoke-test-only). Dec 16 Fly.io run (`2.73 → 3.27` — **invalidated**: `174/189` exact prompt-to-target leaks, `mean_prompt_target_4gram=0.9213`, mismatched temp/prompts). |

## YC W27 Alignment ("Own Your Intelligence")
- **Honest score: `5.4 / 10` today** (strong evaluation/leakage/local-MLX/artifact-ownership foundation; **missing** real enterprise workflow data, regulated-industry wedge, production feedback→retrain loop, and paying customers). See [`01_YC_ALIGNMENT_ANALYSIS.md`](01_YC_ALIGNMENT_ANALYSIS.md).
- **Strategic takeaway:** Brand/docs QA is a **credible fast-entry wedge for a solo founder in India with $0 budget** (low integration friction, public GitHub PRs, clear buyer pain), *provided* we expand into **general workflow QA + intelligence ownership** once 3–5 paying customers validate the loop.

## Pricing Reset (Replacing Unvalidated $4,000 Pilot)
- **Free:** 3-doc public **Intelligence & Factuality Audit** (lead magnet).
- **$99 one-time:** Founding Diagnostic Pack (10 docs + brand YAML + gap report).
- **$249 one-time:** Founding Customer 2-Week Pilot (first 5 customers — replaces `$4,000`!).
- **$149/mo:** Starter Recurring SaaS (1 brand, GitHub PR gate, audit history).
- **$499+/mo:** Custom Model / Private Deployment Add-on (only when fair benchmark proves fine-tuning beats prompting).
*(All prices are hypotheses to test, not validated revenue.)*

## Immediate 30-Day Goal
Stop building features. Run founder-led discovery on **50 verified real companies** (top 20 prioritized; first 5: PostHog, Chainguard, Temporal, PlanetScale, Supabase), book **10–15 calls**, deliver **5 live demos**, and close **2–3 founding paid pilots ($249)** → **1–2 recurring customers ($149/mo)**.
