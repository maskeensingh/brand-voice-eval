# First Five Customer Packets — Verified Public Research & Live VoiceQA Audits

**Audit Date:** 2026-12-23
**Method:** Fetched **15 live HTTP 200 public documentation pages** (3 per company) into local scratch storage (NOT committed to Git; zero third-party copyrighted docs copied into the repo) and ran `voiceqa.evaluator.evaluate_draft()` locally with a neutral developer-docs QA profile (`facts=()` — no invented company facts!).
**Strict Honesty Rule:** Where documentation is already clean, we explicitly report **0 issues found**. Where `too_long`, `missing_tradeoff`, or `hype_punctuation` fired, we label them as **config-tuning artifacts** from our neutral 110-word template — NOT bugs in the prospect's docs. No messages have been sent.

---

## Summary Table — First 5 Verified Decision-Makers

| # | Company | Verified Primary Contact (Alt) | Role & Public Source | Live LinkedIn Slug | Fit Verdict |
|---:|---|---|---|---|---|
| 1 | **PostHog** | **Ian Vanagas** *(alt: Andy Vandervell)* | Editorial Team / Tech Content — [posthog.com/handbook/content](https://posthog.com/handbook/content), `ianvanagas.com` | Verify manually before sending | **Strongest immediate fit** (confirmed AI content-writer agent on PRs) |
| 2 | **Chainguard** | **Kalle Westerling** *(alt: Adrian Mouat)* | Staff DevRel Engineer (joined Feb 2025) — `westerling.nu`, `adrianmouat.com` | Verify manually before sending | **Strong fit** (high-stakes FIPS/FedRAMP/SOC 2 wording + AI/MCP docs) |
| 3 | **Temporal** | **Angela Zhou** *(alt: Tom Wheeler)* | Staff Dev Advocate / Tech Curriculum — `temporal.io/blog`, `tomwheeler.com` | Verify manually before sending | **Medium-strong fit** (docs already spotless; value = multi-SDK drift checks) |
| 4 | **Supabase** | **Craig Cannon** | Head of DevRel & Marketing *(do NOT pitch former Prashant Sridharan)* | Verify manually before sending | **Strong fit** (`llms.txt`, `.md` guides, Docs Weeks, `supabase/evals`) |
| 5 | **PlanetScale** | **Ben Dicken** | Developer Education & Marketing — `benjdd.com` | Verify manually before sending | **Strong fit** (AI assistant disclaimer live + dual Vitess/Postgres docs) |

---

## Packet 1 — PostHog

1. **Documentation Workflow:** Docs & Wizard team treats docs as a product (runnable examples, readable by humans and AI agents). Editorial team (`#team-editorial`) owns technical blogs/newsletters and explicitly rejects generic outsourced/AI filler.
2. **AI Usage Evidence:** Public handbook confirms an automated **content writer agent** (built with **Inkeep**) opens docs PRs whenever code merges into PostHog's monorepo, referencing the codebase and style guide; engineers review before merge.
3. **3 Public Pages Audited (HTTP 200):**
   - `https://posthog.com/handbook/wizard-and-docs` (`7,675 chars`)
   - `https://posthog.com/handbook/content` (`8,020 chars`)
   - `https://posthog.com/docs/getting-started/install` (`3,299 chars`)
4. **Genuine VoiceQA Findings (Honest):**
   - `wizard-and-docs`: **Clean** (`0` prohibited terms, `0` hype/zero-claim hits).
   - `content`: **1 minor hit** — `prohibited_term: "world-class"` inside *"Building a reputation for world-class content"* (subjective handbook goal, NOT a technical bug!).
   - `getting-started/install`: **Clean** (`0` prohibited terms, `0` hype/zero-claim hits).
   - *Config artifacts ignored:* `too_long`, `missing_tradeoff`, and raw-HTML `!` punctuation.
5. **Personalized Audit Summary:** *"Ran a quick public pass across 3 PostHog pages (`wizard-and-docs`, `content`, `getting-started/install`). Zero technical hype or slop — the only word that hit a strict dev-docs list was 'world-class' in the content handbook goal. Real risk isn't hand-written copy; it's PR-triggered agent drafts subtly drifting on flags, limits, or tone."*
6. **LinkedIn Message (Draft — Do NOT Send Yet):**
   > Hi Ian — noticed PostHog's handbook talks about using an Inkeep content-writer agent to draft docs PRs while keeping strict human review against AI filler. I built an open-source, deterministic PR check that catches drifted limits/specs (quoting the exact source fact) and banned hype words before reviewers read the diff. Open to a quick 10-min chat on how your team reviews those agent PRs?
7. **Cold Email (Draft — Do NOT Send Yet):**
   - **Subject:** `Quick question on reviewing Inkeep docs PRs`
   > Hi Ian,
   >
   > I read PostHog's handbook on pairing an Inkeep content-writer agent with engineer review so docs stay accurate without AI filler. I ran a quick check on 3 public pages (`wizard-and-docs`, `content`, `getting-started/install`) — they're remarkably clean (only `"world-class"` in the handbook goal triggered a strict buzzword list).
   >
   > I'm building VoiceQA (MIT open-source, runs locally or in GitHub Actions) to catch subtle spec/number contradictions against PR release notes and flag hype words deterministically before human review.
   >
   > Would you be up for a 10–15 min chat to share how your team currently handles QA on agent-drafted docs PRs? Happy to stay off a sales pitch.
   >
   > Best, [Your Name]
8. **Custom Demo Angle:** Paste a realistic PostHog-style SDK install snippet with a deliberate default/limit mismatch (`128 MB` vs `64 MB` style) + one hype adjective, showing exact source quote + `.md` review export.
9. **Fit Assessment:** **High fit** (already has agent-generated docs PRs + anti-slop culture). **Risk:** strong internal engineering team may prefer building a small internal linter unless ours saves meaningful review time on factual drift.

---

## Packet 2 — Chainguard

1. **Documentation Workflow:** Publishes Chainguard Containers guides, FIPS compliance references, `llms.txt`, an **AI Docs Bundle**, and hosted **MCP servers** (`chainguard-docs`, `cg-api`, `cg-apk`, `cg-versions`, `cg-man`) that feed live docs/package data to AI coding tools.
2. **AI / Quality Evidence:** High-stakes compliance language (**FedRAMP, PCI DSS, SOC 2, NIST CMVP, zero-CVE**) + AI-consumed docs bundle/MCP servers — any wording drift creates legal/enterprise trust risk.
3. **3 Public Pages Audited (HTTP 200):**
   - `https://www.chainguard.dev/docs/chainguard/containers/overview` (`18,347 chars`)
   - `https://www.chainguard.dev/docs/platform/fips/fips-images` (`5,135 chars`)
   - `https://www.chainguard.dev/docs/chainguard/containers/getting-started` (`2,293 chars`)
4. **Genuine VoiceQA Findings (Honest):**
   - `containers/overview`: **0 hype words**; surfaced **2 quantified reduction claims** worth pinning to source benchmarks (`~70% reduction` in unique layer data; `70-85% reduction` in cumulative bytes transferred).
   - `fips-images`: **1 high-stakes phrase** (`zero-CVE`) + **1 `unverifiable` compliance tag** (`FedRAMP`) because no attestation fact sheet was supplied.
   - `getting-started`: **0 hype words**; **3 `unverifiable` compliance tags** (`FedRAMP`, `PCI DSS`, `SOC 2`) when audited with `facts=()`. *(NOT claimed to be false — proves VoiceQA flags compliance mentions when source facts aren't attached!)*
5. **Personalized Audit Summary:** *"Across 3 Chainguard pages (`overview`, `fips-images`, `getting-started`), zero marketing fluff showed up. What VoiceQA flagged are exactly the high-stakes items you'd want pinned to approved attestation/benchmark docs on PRs: `~70%` / `70-85%` reduction stats, `zero-CVE`, and `FedRAMP`/`PCI DSS`/`SOC 2` mentions."*
6. **LinkedIn Message (Draft):**
   > Hi Kalle — saw Chainguard ships both FIPS/FedRAMP docs and hosted MCP doc servers for AI tools. I built a small open-source PR checker (VoiceQA) that flags compliance phrases (`FedRAMP`, `SOC 2`, `zero-CVE`) and % stats whenever a PR lacks matching approved source facts — marking them unverified instead of silently passing. Worth a 10-min chat on how you keep courses & docs aligned with attestations?
7. **Cold Email (Draft):**
   - **Subject:** `Keeping FIPS / compliance wording grounded in docs PRs`
   > Hi Kalle,
   >
   > I noticed Chainguard publishes an AI Docs Bundle and MCP servers alongside strict FIPS/federal compliance docs. I ran a quick neutral pass across 3 public pages (`overview`, `fips-images`, `getting-started`). Zero hype buzzwords — it cleanly surfaced the exact claims that benefit from pinned evidence on PRs (`~70%` / `70-85%` reduction figures, `zero-CVE`, and `FedRAMP`/`PCI DSS`/`SOC 2`).
   >
   > Note: VoiceQA marks those *unverified* (never false) when no attestation doc is attached. I'm looking to learn how your DevRel/docs team actually reviews compliance & course wording before publishing.
   >
   > Open to a quick 10–15 min discovery chat next week?
   >
   > Best, [Your Name]
8. **Custom Demo Angle:** Load a sample security release fact (`"FIPS images validated for OpenSSL module only; not certified for X"`) and show how VoiceQA blocks a contradicting compliance line with exact citation + exports an audit `.md`.
9. **Fit Assessment:** **High fit** (compliance sensitivity + AI-first docs). **Risk:** security-conscious buyer will require local/private CI execution only (good match for our local-first model!) and longer procurement once past pilot.

---

## Packet 3 — Temporal

1. **Documentation Workflow:** Massive encyclopedia + multi-SDK curriculum (`Go`, `TS`, `Python`, `Java`, `.NET`) with `/llms.txt` and raw `.md` endpoints per doc page.
2. **AI / Quality Evidence:** Exact runtime semantics matter (`InitialInterval=1s`, `BackoffCoefficient=2.0`, deterministic Workflows vs retried Activities, AI agent orchestration). Even tiny drift across 5 SDKs breaks developer code.
3. **3 Public Pages Audited (HTTP 200):**
   - `https://docs.temporal.io/encyclopedia/retry-policies` (`17,616 chars`)
   - `https://docs.temporal.io/workflows` (`6,120 chars`)
   - `https://docs.temporal.io/activities` (`4,317 chars`)
4. **Genuine VoiceQA Findings (Honest):**
   - **All 3 pages were 100% CLEAN** — `0` prohibited hype words, `0` unverified compliance claims, `0` strong guarantee/percentage flags. *(Only neutral-template `too_long` and `missing_tradeoff` warnings appeared — ignored as config artifacts!)*
5. **Personalized Audit Summary:** *"Temporal's docs are among the cleanest we scanned — zero hype words or ungrounded compliance claims across `retry-policies`, `workflows`, and `activities`. So I'm not claiming you have a writing problem. Where a deterministic PR checker helps is catching numeric/semantic drift across 5 SDKs (e.g. default backoff or retry behavior) when AI assistants help update tutorials."*
6. **LinkedIn Message (Draft):**
   > Hi Angela — huge respect for the multi-SDK curriculum at Temporal (especially rolling out .NET alongside Go/TS/Python/Java). I scanned 3 public Temporal docs (`retry-policies`, `workflows`, `activities`) with my open-source docs linter — honestly spotless, zero fluff. Curious how your team catches subtle semantic/default drift across SDK tutorials as docs update faster with AI? Open to a 10-min chat?
7. **Cold Email (Draft):**
   - **Subject:** `Quick question on cross-SDK docs consistency`
   > Hi Angela,
   >
   > I ran my open-source docs QA tool (VoiceQA) across 3 Temporal pages (`retry-policies`, `workflows`, `activities`) and wanted to be upfront: they came back completely clean on hype words and unverified claims.
   >
   > Where I'm exploring whether teams actually feel pain is keeping exact defaults and guarantees consistent across 5 SDK curricula when engineers or AI tools draft updates. Would you spare 10–15 min to tell me how your Dev Ed team handles cross-SDK accuracy reviews today?
   >
   > Best, [Your Name]
8. **Custom Demo Angle:** Contrast a clean Retry Policy fact (`"Default InitialInterval is 1 second, BackoffCoefficient 2.0"`) against a drifted tutorial sentence (`"5 seconds"` / `"exactly-once workflow execution"`), showing exact quoted contradiction.
9. **Fit Assessment:** **Medium-strong fit** (great discovery call because docs quality bar is super high; lower urgency *unless* cross-SDK drift hurts them in practice).

---

## Packet 4 — Supabase

1. **Documentation Workflow:** Engineering-integrated docs ("Docs Weeks" / "Kaizen Weeks"), no siloed tech-writing org; publishes `llms.txt`, `llms-full.txt`, and `.md` versions of every guide for AI agents (`supabase/evals`, MCP server, AI Prompts).
2. **AI / Quality Evidence:** Explicitly optimizes docs for coding agents (`llms.txt` + reusable AI prompts). **Craig Cannon** leads DevRel & Marketing and actively builds AI-eval / MCP developer content.
3. **3 Public Pages Audited (HTTP 200):**
   - `https://supabase.com/llms.txt` (`20,000 chars`)
   - `https://supabase.com/docs/guides/platform` (`4,431 chars`)
   - `https://supabase.com/docs/guides/ai-tools/ai-prompts` (`1,933 chars`)
4. **Genuine VoiceQA Findings (Honest):**
   - `llms.txt` & `ai-prompts`: **Clean** (`0` prohibited terms, `0` hype/zero-claim hits).
   - `guides/platform`: **0 hype words**; triggered **3 `unverifiable` compliance warnings** (`HIPAA`, `GDPR`, `SOC 2`) simply because `facts=()` had no linked compliance reference sheet. *(NOT false!)*
5. **Personalized Audit Summary:** *"Zero hype across `llms.txt`, `guides/platform`, and `ai-prompts`. Only `HIPAA`, `GDPR`, and `SOC 2` fired on `guides/platform` as unverified-without-source-facts — highlighting how easy it is for PR checks to ensure compliance scopes stay tied to approved text during rapid Docs Weeks."*
6. **LinkedIn Message (Draft):**
   > Hi Craig — noticed Supabase runs Docs Weeks plus `llms.txt`/`.md` guides and `ai-prompts` specifically so coding agents don't hallucinate. I'm building an open-source PR linter (VoiceQA) that verifies Markdown doc edits against approved release facts (quoting contradictions + flagging unlinked `HIPAA`/`SOC 2`/`GDPR` wording). Would love 10 min to learn how your team audits doc PRs during high-velocity launches?
7. **Cold Email (Draft):**
   - **Subject:** `QA on Supabase docs & llms.txt PRs`
   > Hi Craig,
   >
   > I saw Supabase treats docs as first-class context for AI agents (`llms.txt`, `.md` guides, and `ai-prompts`) and keeps engineers contributing directly via Docs Weeks.
   >
   > I ran a quick neutral pass on 3 public pages (`llms.txt`, `guides/platform`, `ai-prompts`) — zero marketing fluff. On `guides/platform`, the only flags were `HIPAA`, `GDPR`, and `SOC 2` marked *unverified* (not false) simply because no reference attestation file was attached.
   >
   > I'm talking to DevRel leaders to understand whether catching subtle factual/compliance drift in docs PRs is actually a bottleneck today. Open to a 10–15 min chat?
   >
   > Best, [Your Name]
8. **Custom Demo Angle:** Emphasize `Upload .md` + GitHub Actions CI gate (`voiceqa lint`) checking contributor PRs during a Docs Week + `Export .md` audit report.
9. **Fit Assessment:** **High fit** (very high PR velocity, AI-agent consumer focus, strong DevRel ownership under Craig Cannon). **Risk:** likely prefers lightweight GitHub Action / OSS integration over a heavy SaaS dashboard.

---

## Packet 5 — PlanetScale

1. **Documentation Workflow:** Dual-engine documentation (**Vitess/MySQL** + **PlanetScale Postgres** + horizontal sharding), `/docs/llms.txt`, AND an active **AI documentation assistant**.
2. **AI / Quality Evidence:** **Every fetched PlanetScale doc page literally displays:** *"Assistant Responses are generated using AI and may contain mistakes."* Plus high-stakes wording around **`zero-downtime`** failovers/migrations across distinct MySQL vs Postgres behaviors.
3. **3 Public Pages Audited (HTTP 200):**
   - `https://planetscale.com/docs/vitess/schema-changes/branching` (`20,000 chars`)
   - `https://planetscale.com/docs/postgres` (`20,000 chars`)
   - `https://planetscale.com/docs/vitess/schema-changes/deploy-requests` (`20,000 chars`)
4. **Genuine VoiceQA Findings (Honest):**
   - `vitess/schema-changes/branching`: **0 hype buzzwords**; **2 occurrences of `zero-downtime`** (*"zero-downtime failovers"*, *"zero-downtime migrations"*) + live AI-assistant disclaimer banner.
   - `postgres`: **Clean** (`0` hype/zero-claim hits) + live AI-assistant disclaimer banner.
   - `vitess/schema-changes/deploy-requests`: **0 hype buzzwords**; **1 occurrence of `zero downtime`** (*"non-blocking schema changes ... with zero downtime"*) + live AI-assistant disclaimer banner.
5. **Personalized Audit Summary:** *"Zero fluff across PlanetScale's `branching`, `postgres`, and `deploy-requests` docs. The concrete items VoiceQA surfaces are high-trust absolutes (`zero-downtime` / `zero downtime` ×3 across Vitess schema/failover docs) — great candidates to keep paired with exact plan/architecture caveats as Postgres and Vitess evolve side-by-side."*
6. **LinkedIn Message (Draft):**
   > Hi Ben — loved seeing PlanetScale expand into both Vitess and Postgres with `/docs/llms.txt` and an AI docs assistant. I checked 3 public docs (`branching`, `postgres`, `deploy-requests`): zero fluff, just 3 `zero-downtime` claims worth keeping paired with exact caveats across both engines. Curious how your team keeps Vitess vs Postgres limits & claims accurate on fast releases — up for a 10-min chat?
7. **Cold Email (Draft):**
   - **Subject:** `Keeping Vitess vs Postgres doc claims straight`
   > Hi Ben,
   >
   > With PlanetScale maintaining both Vitess and Postgres docs (plus `/docs/llms.txt` and an AI docs assistant), I imagine keeping exact limits and caveats separated across both engines takes real editorial care.
   >
   > I ran a quick open-source pass on `branching`, `postgres`, and `deploy-requests`: zero hype words — just 3 `zero-downtime` claims on the Vitess pages that our tool highlights so teams confirm exact plan/replica conditions stay attached.
   >
   > Would you be open to a 10–15 min chat on how you QA technical docs & blog benchmarks today? (No sales pitch — genuinely validating whether this is a real bottleneck.)
   >
   > Best, [Your Name]
8. **Custom Demo Angle:** Contrast a Vitess limit fact (`"Up to 2,048 tables; default 100 dev branches"`) against a drafted Postgres/Vitess cross-engine mix-up + `"zero downtime"` absolute claim, showing exact contradiction citation.
9. **Fit Assessment:** **High fit** (dual-engine confusion risk + active AI assistant disclaimer + benchmark-heavy blog). **Action before sending:** verify Ben Dicken's current PlanetScale role live on LinkedIn (confirmed active on `benjdd.com`, LinkedIn profile check pending).
