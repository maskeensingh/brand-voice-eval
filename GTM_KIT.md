# Commercial Validation & GTM Kit (Draft — No Outreach Sent)

> **Epistemic notice:** Zero companies have been contacted, zero emails sent, and zero customer commitments exist. All pricing, ROI, and pilot targets are **hypotheses** pending real discovery conversations.

---

## 1. Target Customer Profile (ICP)

- **Stage / Size:** Seed–Series C developer-tools, infrastructure, database, observability, security, or API-first B2B SaaS (15–250 employees).
- **Primary Buyer:** Head of DevRel, Technical Content Lead, Docs Manager, or Staff Engineer owning docs, changelogs, release notes, and engineering blogs.
- **Strong Buying Signals:**
  - Publicly active engineering blog + frequent changelogs in GitHub (Markdown/MDX).
  - Strong, opinionated technical voice that breaks visibly when drafted with generic LLMs.
  - High factual sensitivity (latency figures, CLI flags, API caps, pricing, SOC 2/HIPAA/GDPR claims).
- **Disqualify Early:** SEO volume farms, consumer brands without technical specs, orgs requiring day-one enterprise SOC 2 Type II before a local pilot.

---

## 2. Competitive Landscape & Genuine Differentiation

| Competitor | Core Strength | Gap VoiceQA Targets |
|---|---|---|
| **Writer** | Enterprise AI suite (Palmyra LLMs) + terminology governance & browser linters | Heavy enterprise suite; forces platform migration rather than linting Markdown PRs alongside existing tools |
| **Acrolinx** | Deep linguistic & regulatory conformance scoring (finance/healthcare/DITA) | Built for massive enterprise doc orgs; heavy setup; not aimed at fast-moving DevTools GitHub PR flows |
| **Grammarly Enterprise** | Ubiquitous editor + Brand Tones across Slack/email/docs | Great for everyday writing; weak on technical spec grounding and CI/CD Markdown gating |
| **Vale** | Open-source YAML/Regex prose linter for Markdown + GitHub Actions | Zero fact-checking against supplied specs; cannot distinguish negated caveats (*"does not offer unlimited metrics"*) from false claims |
| **Promptfoo** | Open-source LLM app eval/red-teaming CLI & SDK | Built for app builders testing AI products, not DevRel/Docs leads enforcing voice + release-spec grounding on PRs |

**Genuine Wedge:** *Vale + release-spec factuality checks + calibrated rubric evals in one lightweight GitHub PR workflow.* Works on top of whatever LLM the writer already uses (Cursor, Claude, ChatGPT, local MLX). Fine-tuning is offered **only** when a fair benchmark shows prompting hits a quality or cost ceiling.

---

## 3. Candidate Target List (20 Public B2B SaaS DevTools/Infra Orgs)

> Publicly known companies selected for strong technical voice, active docs/changelogs, and factual sensitivity. **No contact made; verify current team size and public GitHub docs repo before outreach.**

| # | Company | Category | Why Strong Fit (Public Signal) |
|---:|---|---|---|
| 1 | **Honeycomb** | Observability | Opinionated, engineering-first blog & frequent OpenTelemetry docs |
| 2 | **ClickHouse** | Database / OLAP | Deep benchmark-heavy posts where unsupported numbers hurt credibility |
| 3 | **PlanetScale** | Database | Recognizable technical voice, Vitess/MySQL internals, strict accuracy |
| 4 | **Supabase** | Backend / Postgres | High-velocity changelogs & multi-author engineering posts |
| 5 | **Cockroach Labs** | Distributed SQL | Complex technical specs, multi-region guarantees, compliance sensitivity |
| 6 | **Grafana Labs** | Observability | Huge multi-project Markdown docs (Loki, Mimir, Tempo, Prometheus) |
| 7 | **Neon** | Serverless Postgres | Fast-shipping DevTools team with active blog & release notes |
| 8 | **Turso** | Edge SQLite | Strong technical opinions; developer-skeptical audience |
| 9 | **Temporal** | Workflow Infra | Precision API docs and distributed-systems semantics |
| 10 | **Dagger** | CI/CD | Container/BuildKit focus; Git-native engineering culture |
| 11 | **Railway** | App Platform | Direct, developer-friendly changelogs & infrastructure posts |
| 12 | **Render** | App Platform | Frequent release notes, pricing/platform limit sensitivity |
| 13 | **Modal** | Serverless GPU | High technical bar; GPU/latency claims require strict grounding |
| 14 | **Sentry** | Observability / Errors | Distinct, slightly blunt brand voice across blog & product docs |
| 15 | **PostHog** | Product Analytics | Famous anti-fluff, candid engineering & docs voice |
| 16 | **Linear** | Dev Workflow | Extreme editorial restraint; zero hypeTolerance |
| 17 | **Warp** | Developer Terminal | Active product announcements & Rust/AI technical posts |
| 18 | **Axiom** | Log Analytics | High-volume telemetry claims & technical blog presence |
| 19 | **TigerData (Timescale)** | Time-Series Postgres | Benchmark-sensitive SQL/Postgres content |
| 20 | **Chainguard** | Supply Chain Security | Security/compliance claims (FIPS, SOC 2, FedRAMP) carry real legal risk |

---

## 4. 15-Minute Customer Discovery Interview Script

1. **Context (2 min):** How do docs, changelogs, and technical blog posts move from engineering PR/ticket to published today?
2. **LLM usage (2 min):** Are writers or engineers using Claude, ChatGPT, or Cursor to draft them? What breaks most often?
3. **Recent failure (4 min):** Tell me about the last draft that sounded "AI-sloppy" or shipped an inaccurate number, flag, or compliance claim. What did it cost in review time or rework?
4. **Current checks (3 min):** Do you use Vale, Grammarly, or just human review? Where do those miss real mistakes (e.g., negated caveats, unverified benchmarks)?
5. **CI willingness (2 min):** Would you accept a GitHub Action that blocks PRs *only* on high-confidence banned terms/spec contradictions and merely warns on subjective tone?
6. **Buying reality (2 min):** Who owns the budget for DevRel/Docs tooling, and what would justify a small paid pilot vs. building a prompt internally?
7. **Close:** Offer a free 5-doc audit on *their* public changelog/docs — no pitch deck required.

---

## 5. Personalized Outreach Template (Draft Only — Do Not Send Without Approval)

> **Subject:** Quick question about `{Company}` docs/changelog review
>
> Hi `{FirstName}` — I read `{specific_recent_post_or_changelog}`. Loved how `{concrete_technical_detail_no_fluff}`.
>
> I'm building an open-source PR linter (`VoiceQA`) for DevTools teams that checks Markdown docs and changelogs for two things standard prompts/Vale miss: (1) brand voice drift ("AI hype"), and (2) unverified numbers or compliance claims compared against supplied release notes.
>
> Quick honest question, not a pitch: as engineers use AI to draft changelogs/docs, is keeping voice sharp + factually grounded actually a bottleneck for your team, or do human reviews handle it fine?
>
> Happy to run a free, private audit on 3 of your public Markdown docs if useful. Either way, thanks for reading.

---

## 6. Five-Minute Product Demo Script

1. **Min 0–1 (The Problem):** Open `http://127.0.0.1:8000` (after `.venv/bin/python -m voiceqa.cli serve`). Show the sample hyped draft (`mctl v2.6.0 seamlessly unlocks... 60% latency... HIPAA certified`).
2. **Min 1–2 (Live Evaluation):** Click **Evaluate Draft**. Walk through:
   - Deterministic `BLOCKED` verdict (`prohibited_term` hits).
   - Factuality badges separating **`supported`** (`v2.6.0`), **`contradicted`** (`zero downsides`), and **`unverifiable`** (`60%`, `HIPAA certified`).
   - Before-vs-after cleaner preview (honestly labeled as deterministic cleaner, not magic LLM).
3. **Min 2–3 (PR Gate):** Run `.venv/bin/python -m voiceqa.cli lint --brand meridian-cloud --format github brands/meridian-cloud/docs/CHANGELOG.md brands/meridian-cloud/docs/tail-sampling.md` — show blocking errors on hype vs **non-blocking warnings** on compliance claims.
4. **Min 3–4 (Honesty & Rigor):** Open **Benchmarks** tab:
   - Show our **36-case independent stress test** (`prohibited_term F1=1.00`, `overall_flag_fail F1=0.974`, `0` false positives after fixing negation guard!).
   - Show our **fair 3-way ML benchmark** — explicitly tell the truth that LoRA tied strong prompting and copied facts heavily (`0.765`), which is why we don't force fine-tuning on customers!
5. **Min 4–5 (Calibration):** Open **Blind Review** tab — show anonymized A/B/C rating workflow and explain that judge scores stay labeled *uncalibrated* until human reviewers hit `QWK >= 0.70`.

---

## 7. Proposed Paid Pilot & Explicit Success Criteria (Hypothesis)

- **Scope:** 2 weeks, **$2,000–$4,000 fixed** (test price).
- **Deliverables:**
  1. Versioned `brand.yaml` + `rubric.yaml` + `style_guide.md` tailored to customer's licensed docs.
  2. Leak-free golden evaluation set (20–40 customer-approved cases) + baseline-vs-prompted audit.
  3. GitHub Action PR linter running on customer's docs/changelog repo.
  4. Optional fine-tuning test **only** if prompting fails target quality/cost bar.
- **Explicit Go/No-Go Success Criteria:**
  - `>= 90%` recall on customer-defined prohibited terms and explicit forbidden claims.
  - `<= 5%` false-positive rate on blocking CI checks during 2 weeks of real PRs.
  - Reviewer team agrees `>= 70%` of flagged issues are genuinely worth fixing.
  - Saves measurable senior-editor review time (measured against baseline).
- **No-Deploy Rule:** If a custom model loses to strong prompting, deliver the optimized prompt pack + PR linter and recommend *against* fine-tuning.
