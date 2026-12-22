# Product & Business Strategy — VoiceQA (Hypotheses, Not Validated Outcomes)

> **Epistemic notice:** This repository has **zero paying customers, zero live pilot revenue, zero testimonials, and zero validated ARR**. The `$4,000` pilot and `$50,000` first-year ARR figures from earlier drafts are **unvalidated hypotheses** to be tested with real buyer conversations.

---

## 1. Proposed Initial Customer Segment (Narrow Wedge)

- **Segment:** Seed–Series C developer-tools, infrastructure, observability, and API-first B2B SaaS companies (15–200 employees).
- **Primary buyer:** Head of Developer Relations, Director of Technical Content, or Staff Engineer/Docs Lead owning docs, changelogs, release notes, and engineering blogs.
- **Trigger moment:** Team starts drafting docs/changelogs/blog posts with Cursor, Claude, ChatGPT, or internal agents and editors spend hours stripping AI hype ("seamless", "unlock", "game-changing") and catching fabricated latency, pricing, or compliance claims before shipping.
- **Non-customers (disqualify early):**
  - High-volume SEO content farms (want word count, not technical rigor).
  - Consumer lifestyle brands without factual spec constraints.
  - Enterprises requiring day-one SOC 2 Type II / HIPAA before a local pilot.

---

## 2. Specific Pain Point

Engineering-focused B2B SaaS teams face two coupled failures when adopting LLMs for technical writing:
1. **Voice drift ("AI slop"):** Models default to marketing hype, throat-clearing openers, and hedging that alienate skeptical engineer readers.
2. **Silent factual drift:** Even good-sounding drafts invent latency reductions ("reduced latency by 60%"), SLA guarantees ("zero downtime"), or compliance claims ("HIPAA certified") absent from the release ticket or engineering spec.

Existing workflows rely on manual senior-engineer review right before publishing — the scarcest bottleneck on the team.

---

## 3. Honest Competitive Comparison & Differentiation

| Alternative | What it does well | Where it falls short for DevTools teams |
|---|---|---|
| **Strong system prompt + few-shot** | Fast, zero infrastructure, surprisingly strong baseline | Easily drifts across writers/tools; no CI enforcement; no automatic fact-check against PR/release specs |
| **LLM writing assistants (Cursor/Claude/ChatGPT)** | Great draft generation | Each engineer prompts differently; no shared brand version, audit trail, or regression test |
| **Grammar/style tools (Grammarly/Vale)** | Catch typos, passive voice, simple banned-word lists | Cannot verify claims against supplied technical facts or judge whether a real tradeoff is stated |
| **Generic LLM eval tools (Promptfoo/Braintrust)** | Flexible dev eval harnesses | Require ML/eval engineering setup; not packaged as a turnkey brand spec + fact-grounded PR linter |
| **Standalone fine-tuned 7B LoRA** | Cheap/private local inference when proven superior | High maintenance, weak moat as base models improve; only justified when eval shows prompting hits a ceiling |

**Our bet (differentiation hypothesis):** Don't sell LoRA weights as the company. Sell **Brand Voice QA & Enforcement** — a versioned brand spec (`brand.yaml` + `rubric.yaml` + golden eval) paired with a **fact-grounded linter, PR gate, and rewrite loop** that works on top of whatever LLM the customer already uses. Fine-tuning becomes an *optional* deployment backend only when the fair benchmark proves it beats strong prompting.

---

## 4. MVP Feature Boundaries

### Included in MVP (Built Today)
- Versioned brand configuration bundle (`brand.yaml`, `rubric.yaml`, `style_guide.md`, approved/prohibited terminology, length & threshold policies).
- Leakage-gated dataset validation pipeline with provenance & license checks.
- Deterministic Brand Voice Linter + factuality verifier distinguishing `supported`, `contradicted`, and `unverifiable` claims.
- Fair 3-way ML benchmark harness (`base_minimal` vs `base_prompted` vs `lora_tuned`) with bootstrap 95% CIs and blind human-eval packets.
- Judge calibration module (Cohen's κ / QWK / Spearman; never claims calibrated without human ratings).
- FastAPI backend + SQLite history (tenant-ready schema) + offline local dashboard.
- CLI & GitHub Actions PR linter that **never blocks PRs on low-confidence subjective judge scores**.

### Explicitly Excluded Until Validated
- Hosted multi-tenant SaaS auth/SSO/billing/Postgres cluster.
- Automated web scraping of unlicensed customer or third-party content.
- Claimed "10x cheaper / 100x faster" marketing claims without controlled API-cost benchmarks.
- Auto-merging or auto-publishing rewritten content without human review.

---

## 5. Pilot Offering & Pricing Hypotheses (To Test, Not Guaranteed)

| Tier | Hypothesis | Scope | What would prove/disprove it |
|---|---|---|---|
| **Design Partner Discovery** | Free (2–3 teams) | Audit 20–30 existing docs/changelogs + run fair baseline vs strong prompt test | Do editors agree ≥70% of flagged issues matter? |
| **Paid Fixed Pilot** | **$2,000–$4,000** / 2 weeks (hypothesis) | Build versioned brand spec, leak-free golden set, PR linter, and fair prompt-vs-LoRA benchmark on customer's licensed corpus | Willingness to pay & deploy PR check within 14 days |
| **Recurring SaaS / Team Plan** | **$299–$799/mo** per org (hypothesis) | GitHub Action / API quota, versioned brand bundles, factuality checks, drift history, Slack/PR comments | 30-day retention + active weekly PR checks |
| **Enterprise / Private Model Add-on** | **$1,500–$3,000/mo** (hypothesis) | Self-hosted/VPC runner, SSO, custom judge calibration, optional LoRA tuning when benchmark justifies it | Security review + ROI over frontier API prompting |

*Note on $50k Year-1 ARR:* That requires ~6–14 teams on a $300–$700/mo recurring plan or ~2–3 annual enterprise pilots. Treat it strictly as an aspiration until at least 3 design partners pay and renew.

---

## 6. Customer Discovery Questions (Run 10–15 Calls Before Building SaaS Auth)

1. Walk me through the last changelog or technical blog post that felt "off-brand" or shipped a factual error. What happened?
2. How are engineers/DevRel currently using LLMs to draft docs or release notes? Which tools?
3. Who catches hype language or unverified claims today, and how many hours/week does review take?
4. Would you trust a GitHub Action that blocks PRs on banned terms / unverified metrics while only warning on tone?
5. Do you actually need **local/private model hosting**, or is sending drafts to an approved API (OpenAI/Anthropic) fine?
6. Have you tried fixing voice with a system prompt and 5 examples? Where did that fail?
7. What budget line item would this come from (DevRel tools, Eng productivity, Docs/Content, AI infra)?
8. If this caught 80% of off-brand hype + unverified numbers before review, what would make it a "must buy" vs a "nice to have"?

---

## 7. Path to Recurring Revenue

1. **Months 0–1 (Truth & Wedge):** Finish fair local benchmark on Meridian Cloud; publish honest technical write-up including whether LoRA beat strong prompting.
2. **Months 1–2 (Discovery + 3 Design Partners):** Run 10–15 DevRel/Docs Lead calls; convert 2–3 into hands-on pilots using *their* licensed docs + real PRs.
3. **Months 2–3 (PR Bot Retention Loop):** Measure weekly PR checks run, false-positive dismissal rate, and human-judge agreement (target QWK ≥ 0.70 on real customer ratings).
4. **Months 3–6 (SaaS Conversion):** Productize the recurring surface (GitHub App, hosted API + auth, Slack/Linear spec pull for fact grounding) only after ≥2 design partners ask to keep running it after the pilot ends.
