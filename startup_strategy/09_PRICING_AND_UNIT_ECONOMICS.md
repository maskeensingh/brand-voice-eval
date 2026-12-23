# 09 — Pricing Strategy & Unit Economics (Reset From $4,000)

> **Why `$4,000` failed as a first offer:** Zero logos, zero independent case studies, and uncalibrated judge scores create massive buyer friction at `$4,000`. Lower friction dramatically for the **first 5 founding customers** to buy *learning + real production evidence + revenue*.

---

## 1. Competitor Public Pricing Anchors (Researched 2026-12-23)
- **Promptfoo:** MIT free community; custom enterprise.
- **Arize AX:** Free (25K spans) → **`$50/mo` Pro** → custom enterprise.
- **W&B Weave:** Free → **`$60/mo` Pro** → custom enterprise.
- **LangSmith:** Free → **`$39/user/mo`** + trace overages (`$5/1K`).
- **Braintrust:** Free → **`$249/mo` Pro** → custom enterprise.
- **Grammarly Business:** **`~$15–$25+/seat/mo`** annual.
- **Writer / Acrolinx / Patronus:** Custom enterprise annual contracts.
- **Vale:** Free open-source CLI.

## 2. Recommended Initial Pricing Structure (Hypotheses to Test)

| Package | Price (Hypothesis) | Scope & Deliverables | Dataset / Workflows | Compute Cost | Founder Time | Est. Gross Margin* | Customer Owns |
|---|---:|---|---|---:|---:|---:|---|
| **Free Intelligence Audit** | **`$0`** | 3 public docs audited + `.md` report + 15-min review | 3 docs, 1 brand | `$0` (local) | `20 min` | Lead magnet | Exported report |
| **Diagnostic Pack** | **`$99` one-time** | 10 docs audited + starter `brand.yaml` + gap list | 10 docs, 1 brand | `$0` (local) | `60 min` | ~`95%` (excl. labor) | YAML + report |
| **Founding Customer Pilot (First 5)** | **`$249` one-time** | 2-week pilot: custom `brand.yaml` + `rubric.yaml` + 25-case eval set + GitHub Action PR check + Day-10 before/after report | ≤30 docs, 1 workflow, **no** fine-tuning | `$0–$2` | `4 hrs` | ~`95%` (excl. labor) | Brand config, eval set, reports |
| **Starter Recurring SaaS** | **`$149/mo`** (target `$299/mo` after 5 logos) | Ongoing PR gate (up to 200 checks/mo), versioned rules, monthly drift memo, email support | 1 brand, 1 repo | `<$5/mo` | `30 min/mo` | ~`92%` (excl. labor) | All configs, eval sets, history |
| **Custom Model / Private Deploy Add-on** | **`$499+/mo`** + setup | Only when fair benchmark proves prompting fails! Includes clean QLoRA tuning + evaluation + Ollama/vLLM handoff | 150–300+ licensed examples, 1 workflow | `$10–$40/mo` (or customer GPU) | `6–10 hrs` setup | ~`85%` | Training set, LoRA adapter (per base license), evals |

*\*Software gross margin excludes founder opportunity-cost labor. Track real hours/customer carefully so services never masquerade as SaaS.*

## 3. Hard Scope Caps (Protect Solo-Founder Sanity)
- **NO** unlimited revisions, unlimited doc uploads, or custom Slack support on `$149/mo`.
- **NO** free fine-tuning (our own `EXP-004` proved prompting often ties small LoRAs!).
- **NO** hosted multi-customer SaaS until security checklist in `SECURITY_AUDIT.md` is done.

## 4. How to Test Willingness to Pay on Calls
Ask *after* quantifying their pain (never blurt price first):
1. *"If this ran on your PRs and caught the issues we just saw, would `$149/mo` come off a team card or need VP approval?"*
2. *"For our first 5 teams, we're offering a 2-week pilot at `$249` to prove it on your real docs — no auto-renewal. Is there any reason that wouldn't be worth testing next week?"*
3. **Price-raise trigger:** Raise founding pilot `$249 → $750 → $1,500` and SaaS `$149 → $299 → $499/mo` **only after** `3` customers pay promptly, complete 30+ days active weekly use, and report measurable time saved or caught errors!
