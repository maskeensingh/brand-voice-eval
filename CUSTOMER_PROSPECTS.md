# Customer Prospect List & Outreach Drafts (20 B2B SaaS Targets)

> **Important:** All entries use **publicly observable product/blog/docs signals only** (verified via web search on 2026-12-22). **Zero contacts, email addresses, internal pain claims, or willingness to pay are invented. No messages have been sent.**

---

## Prioritized Target Table (20 Public DevTools / Infrastructure SaaS Orgs)

| # | Company | Category | Public Docs / Content Signal | Why VoiceQA Might Matter | Public Buyer Role Titles | Personalized Outreach Angle |
|---:|---|---|---|---|---|---|
| 1 | **Honeycomb** | Observability | High-volume PR merges, engineering blog covering AI/SLO/goal engineering, OpenTelemetry docs | Rapidly shipping AI/observability features creates risk of hype drift & unverified latency/cost claims | Head of DevRel, Director of Docs | Reference their engineering post on scaling PR velocity with AI and ask how docs/changelogs keep factual rigor |
| 2 | **PlanetScale** | Database (MySQL/Postgres) | Active engineering blog (Postgres expansion, Insights Agent, MCP server, post-quantum TLS) | Multi-engine docs make version/feature contradictions costly with skeptical DB engineers | Head of Content, VP Developer Experience | Tie to maintaining crisp Postgres vs. MySQL accuracy across frequent changelog releases |
| 3 | **Supabase** | Backend / Postgres | Rapid release cadence, CLI v3, MCP server docs, agentic debugging & Connected Logs | Multi-author open-source + employee docs increase voice drift and unverified feature claims | Docs Lead, Head of DevRel | Ask how they lint contributor/AI-assisted PRs for tone & exact CLI flag accuracy beyond Vale |
| 4 | **PostHog** | Product Analytics | Famous blunt anti-fluff voice; public "context mill" posts on AI-context quality across 20+ products | Protects an iconic brand voice against generic LLM slop across many product teams | Content Lead, Product Marketing Lead | Highlight deterministic anti-fluff + spec-grounded PR checks aligned with their public voice |
| 5 | **Sentry** | Observability / Errors | Seer Agent, Sentry MCP, active security research blog (`PIChef` prompt injection testing) | Strong direct voice + security sensitivity makes unverified claims and prompt injection relevant | Head of DevRel, Technical Writing Manager | Mention `PIChef` / MCP docs angle and ask about guarding docs PRs against hallucinated claims |
| 6 | **Chainguard** | Supply Chain Security | Chainguard Assemble, Agent Skills, Harness microVMs, MCP docs server | Compliance/security wording (zero-CVE, FIPS, SOC 2) carries high legal & trust risk | Director of Technical Content, Security Docs Lead | Lead with unverified compliance-claim warnings (`SOC 2`/`HIPAA`/`FedRAMP`) on Markdown PRs |
| 7 | **Temporal** | Durable Execution | Temporal Cloud (Azure GA), OpenAI Agents SDK guides, multi-language SDK docs | Exact distributed-systems semantics (retries, guarantees, limits) must never be overstated | Head of Developer Education, Staff Tech Writer | Focus on catching subtle feature-polarity errors (*"guarantees"* vs *"at-least-once"*) in docs |
| 8 | **Neon** | Serverless Postgres | Postgres 18/19 releases, Neon AI Gateway, realtime docs, embedded TS `psql` CLI | Very high release cadence creates frequent version/limit mismatch opportunities | Head of DevRel, Docs Lead | Reference Postgres 18/19 + AI Gateway launches and ask about automated release-note checks |
| 9 | **Turso** | Edge SQLite | Rust rewrite (Limbo), MVCC Beta v0.5.0, partial sync docs & deep technical posts | Sharp technical opinions + beta-vs-GA feature caveats require exact wording | Head of DevRel, Founder/CTO | Focus on preventing docs from stating beta features are GA or claiming unsupported concurrency |
| 10 | **Modal** | Serverless GPU | Agent sandboxes, Modal-Bench, GPU tiers, latency-sensitive inference docs | Hardware/GPU/benchmark claims demand strict fact grounding against internal specs | DevRel Lead, Head of Marketing | Ask how they verify latency/GPU numbers in launch announcements before shipping |
| 11 | **ClickHouse** | OLAP Database | Benchmark-heavy engineering blog, vectorized execution & compression deep dives | Unverified percentage improvements destroy credibility with database engineers | Head of Technical Marketing, Content Lead | Highlight automatic unverifiable-percentage detection (`55% faster` without source fact) |
| 12 | **Cockroach Labs** | Distributed SQL | Multi-region ACID docs, Raft/optimizer engineering blog, enterprise compliance copy | Complex consistency/residency guarantees cannot afford subtle negations or overclaims | Director of Docs, Product Marketing Lead | Lead with data-residency & negation-safe contradiction checks |
| 13 | **Grafana Labs** | Observability | Massive multi-project Markdown docs (Loki, Mimir, Tempo, Prometheus) | Large distributed contributor base increases terminology & tone drift | Documentation Engineering Manager | Position as spec-grounded extension alongside Vale in GitHub Actions |
| 14 | **Linear** | Dev Workflow | Ultra-restrained, crisp product changelog and release notes | Zero tolerance for fluff ("seamless", "game-changing", "we are thrilled") | Head of Marketing, Editorial Lead | Short, respectful note on protecting minimal, calm product-release writing |
| 15 | **Warp** | Developer Terminal | Active AI/terminal product releases, changelog, Rust technical posts | Frequent AI-feature launches need sharp distinction between factual limits and hype | Head of DevRel, Product Marketing | Ask how AI-assisted launch drafts are reviewed for hype & accuracy |
| 16 | **Railway** | App Platform | Frequent changelog updates, platform limits & pricing docs | Operational limits (volumes, networking, timeouts) change often and break trust if stale | Head of Community/DevRel | Offer quick audit of 3 public changelog entries for stale numbers/limits |
| 17 | **Render** | App Platform | Release notes, deployment guides, managed Postgres/Redis limits | Easy for AI-drafted tutorials to invent unsupported flags or SLA guarantees | Docs Manager, Developer Marketing | Focus on catching unverified SLA/timeout claims before merging docs PRs |
| 18 | **Axiom** | Log Analytics | High-scale event/log docs, structured query blog content | Retention, compression, and throughput numbers require strict grounding | Head of DevRel, Content Lead | Tie to numerical contradiction detection across retention/tier docs |
| 19 | **Dagger** | CI/CD | Container/BuildKit engineering blog, Go/SDK docs | Developer-native audience allergic to marketing clichés; loves CI-first tooling | Head of DevRel, Engineering Docs Lead | Pitch lightweight GitHub Action PR check (no bulky SaaS suite) |
| 20 | **Datadog** | Observability | Massive engineering blog & multi-product API docs (eBPF, APM, security) | High volume of technical posts & compliance claims (larger enterprise ACV) | Senior Manager, Technical Docs / Eng Blog | Deprioritize behind #1–#10 (longer enterprise procurement cycle) |

---

## Ready-to-Review Outreach Drafts (Top 5 Priority — **NOT SENT**)

### Draft 1 — Chainguard (Security / Compliance Angle)
> **Subject:** Flagging unverified compliance wording in Markdown PRs
>
> Hi `{FirstName}` — I've been following Chainguard's recent Assemble and Harness updates. In security docs, one unverified claim (or a slightly loose "compliant/certified" phrase) creates outsized trust and legal risk.
>
> I'm building an open-source PR linter (`VoiceQA`) that checks Markdown docs and changelogs against supplied release specs — flagging unverified compliance/benchmark claims and hype drift as PR annotations (never blocking on subjective tone).
>
> Honest question: as AI speeds up doc drafting, is reviewing PRs for factual accuracy + brand voice a real bottleneck on your team, or does your existing workflow catch it comfortably? No pitch — happy to run a free local audit on 3 public docs if useful.

### Draft 2 — PostHog (Anti-Fluff / Context Engineering Angle)
> **Subject:** Protecting PostHog's voice across AI-assisted docs PRs
>
> Hi `{FirstName}` — loved your posts on context engineering and the "context mill" for keeping agents grounded across 20+ products.
>
> One gap I keep seeing is the reverse direction: enforcing a distinctive anti-fluff voice *plus* factual grounding against release notes right inside GitHub PRs, without relying on bulky enterprise suites.
>
> Is keeping AI-assisted copy sounding like PostHog (and free of made-up numbers) actually painful for your editors today, or already solved internally?

### Draft 3 — Supabase (High-Velocity Open-Source Docs Angle)
> **Subject:** Quick question on Supabase changelog/docs PR review
>
> Hi `{FirstName}` — with CLI v3, Connected Logs, and MCP shipping so quickly, keeping community and AI-assisted docs PRs accurate on exact flags/limits must take serious editor time.
>
> I built a lightweight CLI/GitHub Action (`VoiceQA`) that pairs Vale-style banned-word blocking with spec-grounded contradiction checks (e.g., catching `10s` vs `5s` timeout mismatches or `"supports X"` vs `"does not support X"`).
>
> Would a non-blocking GitHub Action like that help your docs team, or do humans handle review easily?

### Draft 4 — Temporal (Exact Semantics Angle)
> **Subject:** Catching "guaranteed" vs "at-least-once" drift in docs PRs
>
> Hi `{FirstName}` — distributed-systems docs are unforgiving: one casual rewrite that turns a requirement or retry limit into a blanket guarantee breaks trust immediately.
>
> I'm validating a local PR linter that compares Markdown docs/release notes against release-spec bullets, distinguishing hard contradictions (with exact source quotes) from unverified claims.
>
> Curious whether your tech writers hit that problem as more drafts start in AI tools — open to a 10-minute chat?

### Draft 5 — PlanetScale (Multi-Engine Technical Accuracy Angle)
> **Subject:** Quick question on Postgres + Vitess docs consistency
>
> Hi `{FirstName}` — with PlanetScale shipping fast across both Vitess/MySQL and Postgres (plus Insights Agent & MCP), I'm curious how your team catches subtle version/feature mismatches in release notes and blogs.
>
> Building a developer-first QA tool that runs deterministic voice + factuality checks in CI. Not selling anything yet — just trying to learn if this is a real pain or a "nice to have" for top docs teams.
