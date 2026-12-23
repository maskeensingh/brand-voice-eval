# Sales Operating System — First Design Partner Acquisition

> **Current status:** **Pre-outreach (`0` sent, `0` replies, `0` meetings, `$0` revenue).**
> **Rule:** Never invent contact names, emails, replies, objections, or buying intent. Unverified contact fields are marked `pending`. **Do NOT send any message until the founder approves both recipient and final text.**

---

## 1. The Offer (Not a 7B Model!)

**Two-Week Brand Voice & Factuality QA Pilot** (`$2,000–$4,000` negotiable hypothesis)
- An **evidence-grounded AI writing quality-control workflow** for technical B2B SaaS teams — runs locally or in your private GitHub Actions runner alongside whatever LLM writers already use.
- **Potential outcomes to validate (not guaranteed claims):**
  - Catch unsupported marketing claims and unverified compliance/benchmark phrasing.
  - Flag contradictions against approved release notes/product specs with exact source quotes.
  - Block prohibited brand terminology deterministically.
  - Reduce repetitive manual editorial review work.
  - Export traceable Markdown/JSON review reports.

---

## 2. Top 10 Ranked Prospects (Public Evidence Only)

| Rank | Company | Public Workflow Evidence (Source) | Buyer Role | Contact / Profile | Status |
|---:|---|---|---|---|---|
| **1** | **PostHog** | Handbook publicly confirms automated **"content writer agents"** draft docs on PR merges + Content team bans generic AI filler (`posthog.com/handbook`) | Content & Editorial Lead / Wizard & Docs Lead | `pending (LinkedIn/handbook lookup)` | `DRAFT` |
| **2** | **Chainguard** | Security docs + container/agent catalog + MCP docs server (`chainguard.dev/docs`); high legal risk on FIPS/SOC 2 phrasing | Director of Technical Content / Security Docs Lead | `pending` | `DRAFT` |
| **3** | **Supabase** | High-velocity open-source docs & CLI v3/MCP releases (`github.com/supabase/supabase`, `supabase.com/docs`, Discord) | Docs Lead / Head of DevRel | `pending` | `DRAFT` |
| **4** | **Temporal** | Multi-language SDK docs + Azure GA & Agents SDK guides (`github.com/temporalio/documentation`) | Head of Developer Education / Staff Tech Writer | `pending` | `DRAFT` |
| **5** | **PlanetScale** | Active multi-engine (Vitess/MySQL + Postgres) changelog + Insights Agent (`github.com/planetscale/cli`) | Head of Content / VP Developer Experience | `pending` | `DRAFT` |
| **6** | **Neon** | Fast Postgres 18/19 + AI Gateway + CLI releases (`github.com/neondatabase/website`) | Head of DevRel / Docs Lead | `pending` | `DRAFT` |
| **7** | **Turso** | Rust rewrite (Limbo), MVCC Beta v0.5.0, edge docs (`github.com/tursodatabase/turso-docs`) | Head of DevRel / Founder | `pending` | `DRAFT` |
| **8** | **Sentry** | `sentry-docs` repo, Seer Agent/MCP, security research incl. `PIChef` (`github.com/getsentry/sentry-docs`) | Head of DevRel / Tech Writing Manager | `pending` | `DRAFT` |
| **9** | **ClickHouse** | Benchmark-heavy `clickhouse-docs` & changelogs (`github.com/ClickHouse/clickhouse-docs`) | Head of Technical Marketing / Content Lead | `pending` | `DRAFT` |
| **10** | **Honeycomb** | Engineering posts on high-volume AI-assisted PR merges + OpenTelemetry docs (`github.com/honeycombio/refinery`) | Head of DevRel / Director of Docs | `pending` | `DRAFT` |

*(No verified individual email addresses exist in public search output; founder must identify the exact current person on LinkedIn / company team page before sending.)*

---

## 3. Recommended First 5 to Approach
1. **PostHog** — *Strongest public signal*: literally runs automated doc-drafting agents on PRs while publicly opposing generic AI filler.
2. **Chainguard** — *Highest error cost*: unverified security/compliance wording carries immediate legal & buyer-trust risk.
3. **Supabase** — *Highest PR volume*: frequent SDK/CLI/docs PRs make voice + flag accuracy immediately testable.
4. **Temporal** — *Highest semantic rigor*: confusing retry/guarantee language breaks distributed-systems credibility.
5. **PlanetScale** — *Dual-engine complexity*: frequent Postgres + Vitess docs increases version/feature mismatch exposure.

---

## 4. Personalized Outreach Drafts — LinkedIn DM + Cold Email (**NOT SENT**)

### #1 PostHog
- **LinkedIn DM:** *"Hi {Name} — read your handbook note about engineers using content writer agents when PRs merge while keeping PostHog's blunt, non-AI voice. Curious: how do you verify those drafted PRs don't slip in unsupported claims or drift from release facts? Building a lightweight PR check — open to a 10-min chat?"*
- **Cold Email:**
  - *Subject:* Quick question on PostHog's PR doc-writing agents
  - *Body:* Hi {Name} — I read in PostHog's handbook that engineers use content writer agents to update docs on PR merges, and that your Content team actively avoids generic AI filler. I'm building a lightweight, open-source PR linter (`VoiceQA`) that checks Markdown docs against supplied release facts (flagging contradictions and banned hype terms without blocking on subjective tone). Genuine question, not a pitch: is QA'ing agent-drafted docs for factual accuracy and voice drift actually painful today, or already solved internally? Would appreciate 10 minutes to learn.

### #2 Chainguard
- **LinkedIn DM:** *"Hi {Name} — following Chainguard's docs and MCP server updates. In security docs, one loose 'certified/compliant' phrase creates real risk. Is checking Markdown PRs for unverified compliance wording a time sink today? Building a local PR linter — open to a quick 10-min chat?"*
- **Cold Email:**
  - *Subject:* Flagging unverified compliance wording in Markdown PRs
  - *Body:* Hi {Name} — I've been reading Chainguard's Assemble and docs updates. When technical docs move fast (especially with AI drafting), unverified certification or compliance phrases are easy to miss during manual review. I'm exploring a small PR linter that checks Markdown against approved specs and warns (without noisy blocking) on unverified compliance/metric claims. Is that a real workflow bottleneck for your team, or already handled cleanly?

### #3 Supabase
- **LinkedIn DM:** *"Hi {Name} — with Supabase CLI v3, Connected Logs, and MCP shipping so quickly, how are you checking contributor/AI-assisted docs PRs for flag/limit mismatches and hype creep beyond Vale? Just doing discovery calls right now — 10 min sometime?"*
- **Cold Email:**
  - *Subject:* Quick question on Supabase docs/changelog PR review
  - *Body:* Hi {Name} — between `supabase/supabase` docs, SDK changelogs, and frequent launches, keeping exact flags and limits accurate across AI-assisted drafts takes real editor time. I built a small local CLI/GitHub Action that pairs banned-word checks with automatic spec-vs-draft contradiction detection (e.g., `10s` vs `5s` timeouts). Not pitching — would love 10 minutes to learn whether that's useful or unnecessary for your workflow.

### #4 Temporal
- **LinkedIn DM:** *"Hi {Name} — distributed-systems docs are unforgiving when an AI rewrite turns an 'at-least-once' caveat into a blanket guarantee. Is spec-checking drafts actually painful for your tech writers today? Open to a quick 10-min sanity check?"*
- **Cold Email:**
  - *Subject:* Catching guarantee/limitation drift in Temporal docs PRs
  - *Body:* Hi {Name} — reading through `temporalio/documentation`, exact phrasing around retries, failures, and guarantees matters enormously. I'm testing a lightweight PR linter that compares drafts against supplied engineering facts and highlights numerical or feature-polarity contradictions with source quotes. Is keeping AI-assisted doc drafts faithful to specs a real problem on your team, or mostly fine today?

### #5 PlanetScale
- **LinkedIn DM:** *"Hi {Name} — with PlanetScale shipping across both Vitess/MySQL and Postgres plus Insights Agent, curious how your content/docs team catches version or feature mismatches before publish. Building a local linter — open to 10 min of honest feedback?"*
- **Cold Email:**
  - *Subject:* Checking Postgres vs. Vitess consistency in release notes
  - *Body:* Hi {Name} — shipping fast across both MySQL/Vitess and Postgres makes stale versions or cross-engine feature claims easy to miss in release notes and blogs. I'm building an evidence-grounded Markdown linter that flags contradictions against supplied release bullets. Just doing early discovery — worth a 10-minute chat to hear how review works today?

### #6 Neon
- **LinkedIn DM:** *"Hi {Name} — with Neon's fast Postgres 18/19 and CLI release cadence, do reviewers spend much time verifying exact numbers and limits in release notes? Building a small PR check and looking to learn — 10 min?"*
- **Cold Email:** *Subject:* Neon release-note QA — real pain or solved? — *Hi {Name}, love the shipping speed across `neondatabase/website` and `neonctl`. Quick discovery question: do AI-assisted release notes create extra editing work catching stale versions/limits, or does manual review keep up? Happy to keep it to 10 minutes.*

### #7 Turso
- **LinkedIn DM:** *"Hi {Name} — following Turso's Rust rewrite and MVCC Beta updates. Is stopping beta caveats from reading like GA guarantees ever an issue in docs PRs? Doing 10-min discovery chats right now."*
- **Cold Email:** *Subject:* Beta caveats vs. GA claims in Turso docs — *Hi {Name}, congrats on the Rust/MVCC progress. Curious whether reviewing drafts for exact beta limits (and zero AI fluff) is painful enough to care about a lightweight PR check, or already easy internally?*

### #8 Sentry
- **LinkedIn DM:** *"Hi {Name} — saw Sentry's docs repo and `PIChef` prompt-injection work. Curious how your team guards docs/changelog PRs against hype drift or unsupported claims before merge. Open to 10 min?"*
- **Cold Email:** *Subject:* Quick discovery question on `sentry-docs` review — *Hi {Name}, with Seer/MCP and frequent launches, how much time do editors spend stripping hype or fact-checking AI-drafted docs? Testing an open-source, spec-grounded PR linter — would value 10 minutes of candid perspective.*

### #9 ClickHouse
- **LinkedIn DM:** *"Hi {Name} — ClickHouse's content is deeply benchmark-driven. Is catching unverified percentages/throughput claims before review a real bottleneck, or already tightly gated? Quick 10-min chat?"*
- **Cold Email:** *Subject:* Unverified benchmark claims in drafts — *Hi {Name}, database readers immediately punish unsupported numbers. Building a small linter that flags claims absent from supplied specs as non-blocking warnings. Curious if that's actually useful for your review team.*

### #10 Honeycomb
- **LinkedIn DM:** *"Hi {Name} — appreciated Honeycomb's candid post on higher PR volume with AI. Has that added review load for docs/changelog editors catching tone drift or spec errors? 10-min chat?"*
- **Cold Email:** *Subject:* Docs QA after higher AI PR volume — *Hi {Name}, loved Honeycomb's post on scaling PR throughput with AI. Wondering whether the downstream review bottleneck hit docs and changelogs too — open to 10 minutes to learn how you handle it.*

---

## 5. 15-Minute Discovery-Call Script (Do Not Pitch First!)

1. **Workflow (3 min):** *"Walk me through how a changelog, doc update, or blog post gets from an engineering PR/spec to published."*
2. **AI usage (3 min):** *"Where are writers or engineers using Claude, Cursor, ChatGPT, or agents to draft today? What breaks most often?"*
3. **Editing cost & frequency (3 min):** *"How many docs/changelogs ship per week? How long does a senior editor or engineer spend fixing tone or fact-checking each one?"*
4. **Recent failure (3 min):** *"Tell me about the last draft that slipped an off-voice phrase, stale limit, or unsupported claim. What happened?"*
5. **Existing tools & budget (2 min):** *"Do you use Vale, Grammarly, Writer, or internal prompts? Where do they miss? Who owns budget if something saved real hours?"*
6. **Pilot Decision Framework (internal gate after call):**
   - **Offer paid 2-week pilot ($2K–$4K negotiable)** *only if*: (a) ships ≥3 docs/changelogs per week, (b) names a concrete pain (hours/week OR factual/compliance risk), (c) has an owner willing to share 15–30 approved docs + 45 min review time.
   - **Otherwise:** Thank them, log objection, ask for one referral, move on.

---

## 6. Honest Objection Answer: *"Why pay for this instead of Claude, GPT, Grammarly, Writer, or Vale?"*

- **Vs. Claude / GPT prompts:** Strong prompting is great (our own fair benchmark showed prompted 7B **tied** a tiny LoRA on quality!). What prompts lack is a **repeatable, versioned PR check** with deterministic banned-term blocking, exact source-quote contradiction detection, and audit exports across every contributor.
- **Vs. Vale:** Vale is awesome for regex/YAML style rules (and free!). It does **not** compare drafts against release-spec facts to catch `128 MB` vs `64 MB`, `"supports X"` vs `"does not support X"`, or em-dash negations.
- **Vs. Grammarly / Writer:** Those are broad enterprise writing suites focused on everyday communication or replacing your authoring platform. VoiceQA stays small and Git-native on top of the LLM your engineers already use.
- **Honest caveat:** If your current workflow already catches mistakes cheaply and fast, **you should not pay for this.** Our pilot exists to prove (or disprove) whether it earns its keep on your actual PRs.

---

## 7. Exact Actions Required From Founder to Begin Customer Conversations
1. Pick 5 companies from **Section 3** (`PostHog`, `Chainguard`, `Supabase`, `Temporal`, `PlanetScale`).
2. Look up **1 real, current human** in the listed buyer role on LinkedIn or each company's public team page; verify their profile URL and update `OUTREACH_TRACKER.csv`.
3. Confirm final personalized message text and **send manually** (no automated blasting).
4. After 3–5 discovery calls, fill real responses/objections in `OUTREACH_TRACKER.csv` and adjust pricing/scope accordingly.
5. Separately, run 2 independent humans through [HUMAN_EVAL_GUIDE.md](HUMAN_EVAL_GUIDE.md) to move judge calibration off `PENDING`.
