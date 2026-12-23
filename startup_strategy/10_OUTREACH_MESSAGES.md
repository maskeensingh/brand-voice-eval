# 10 — Ready-to-Use Customer Messages (NO Technical Jargon, NO Spam)

> **Rules:** Never lead with *LoRA, quantization, or fine-tuning*. Never claim affiliation with YC. Never claim past customer results. **Do NOT send any message without founder approval.**

---

## A. Core Lifecycle Message Templates

### 1. LinkedIn Connection Request (<280 chars)
- **Short:** *"Hi {Name} — enjoyed your work at {Company}. Building a lightweight PR check that catches hype drift and spec mismatches in Markdown docs. Would love to connect and learn how your team reviews docs today."*
- **Personalized:** *"Hi {Name} — read {specific_post_or_handbook_line} at {Company}. Curious how your editors handle factual accuracy + tone when drafts move fast. Building a tiny open-source docs linter — happy to connect!"*
- **CTA:** Accept connection (no pitch!).

### 2. LinkedIn Message After Acceptance
- **Short:** *"Thanks for connecting, {Name}! Quick honest question (not a pitch): do your editors spend meaningful time stripping AI hype or checking release numbers/caveats in docs PRs? Happy to share a free 3-doc audit if useful, or just hear how you handle it."*

### 3. Cold Email (Standard)
- **Subject:** `Quick question on {Company} docs/changelog review`
- **Body:** *"Hi {Name} — {specific_public_signal}. I'm building a lightweight PR linter (`VoiceQA`) that reads Markdown docs next to release specs, blocks banned marketing terms, and quotes the exact source when a number or caveat drifts. Not pitching — is keeping fast-moving drafts accurate and on-voice actually painful for your team today, or already solved? Open to a 10–15 min chat?"*

### 4. Founder-to-Founder Email
- **Subject:** `{Company} docs QA — honest 10-min question`
- **Body:** *"Hey {Name} — I'm a solo founder building an open-source Markdown QA check after seeing AI drafts quietly invent latency stats and soften technical caveats. Loved {specific_thing} at {Company}. Would you spare 10 minutes to tell me if that problem is real for you, or if I'm solving a non-problem?"*

### 5. X Direct Message
- **Short:** *"Hey {Name} — big fan of {Company}'s docs/changelog voice. Quick question: are AI-assisted drafts ever sneaking fluff or stale numbers into PRs? Building a tiny GitHub check for that — 10-min chat sometime?"*

### 6. Relevant Community Intro (Slack/Discord — No Link Spam)
- **Body:** *"Hey folks — I'm working on an open-source CLI that checks Markdown docs/changelogs against release-note bullets to catch unverified numbers, hype words, and feature contradictions before PR merge. Curious how teams here currently QA AI-assisted docs beyond Vale. Happy to share results (including where it still fails!)."*

### 7. Agency Partnership Proposal (B2B Tech Content Agencies)
- **Subject:** `Idea for checking 5+ client voices automatically`
- **Body:** *"Hi {Name} — saw {Agency} writes technical content for multiple DevTools clients. Switching tone and product specs per client is brutal to QA by hand. Could I run a free 3-draft audit on one anonymized/public sample to show how a per-client YAML rule pack + fact-checker behaves?"*

### 8. Referral Request (Post-Good Call)
- **Body:** *"Thanks for the candid feedback, {Name}. Since you know a few other Docs/DevRel leads dealing with fast AI-assisted PRs, is there 1 person you'd be comfortable introducing me to for a 10-min discovery chat?"*

### 9. Follow-Up After 3 Days
- **Body:** *"Bumping this once, {Name} — totally fine if docs QA isn't a bottleneck right now. If useful, I can run our local linter on 3 public {Company} changelog entries and send a 1-page note (no call required)."*

### 10. Final Follow-Up (Day 8)
- **Body:** *"Closing the loop so I don't clutter your inbox, {Name}. If catching stale numbers or hype creep in docs PRs ever becomes painful, feel free to ping me anytime. Best of luck with {upcoming_or_recent_launch}!"*

### 11. Discovery Call Invitation
- **Body:** *"Would love to grab 15–20 min to hear how {Company} reviews docs/changelogs today and share a quick 5-min demo only if relevant. Here are two times that work for me (IST/EST/PST friendly): {slot1} or {slot2}."*

### 12. Post-Demo Follow-Up
- **Body:** *"Thanks for the time today, {Name}! Attached is the `.md` audit report from the draft we tested (with source citations and limitations). Based on what you shared about {specific_pain}, want to test a 2-week Founding Pilot (`$249`, no auto-renewal) on 15–25 approved docs starting {date}?"*

### 13. Paid Pilot Proposal Message
- **Body:** *"Here's the simple 1-page pilot scope: we build your `brand.yaml` + golden eval set, run the PR check locally or in your private GitHub Action for 2 weeks, and deliver a measured Day-10 before/after report. `$249` founding rate (first 5 teams, no renewal lock-in). Reply 'go' and I'll send the checklist."*

### 14. Customer Onboarding Message
- **Body:** *"Excited to kick off, {Name}! To start Day 1 cleanly: please share (1) 10–20 approved non-secret Markdown docs/changelogs, (2) 5–10 banned words/phrases you hate seeing, and (3) one technical owner who can confirm true errors vs false positives. We keep everything local — no confidential data leaves your control."*

---

## B. Personalized Messages for Top 20 Prospects (Drafts — NOT SENT)
*(Full contact status & public source URLs in [`06_VERIFIED_PROSPECTS.csv`](06_VERIFIED_PROSPECTS.csv) & [`07_TOP_20_CUSTOMER_PACKETS.md`](07_TOP_20_CUSTOMER_PACKETS.md).)*

1. **PostHog (Ian Vanagas):** *"Hi Ian — read PostHog's handbook on refusing AI blog filler while Wizard & Docs serves both engineers and agents. Curious whether reviewing fast PRs (incl. agent-drafted docs) for stale facts or tone drift takes real editor time today? Open to a 10–15 min chat?"*
2. **Chainguard (Kalle Westerling):** *"Hi Kalle — saw your Chainguard Checks workshops on agent-driven CI. Curious whether catching loose 'certified/compliant' phrasing or hype in Markdown docs PRs would help or duplicate internal checks? 10–15 min?"*
3. **Temporal (Angela Zhou):** *"Hi Angela — loved your multi-SDK `learn.temporal.io` work. Across Go/TS/Py/Java/.NET, is keeping retry/guarantee phrasing exact painful when drafts move fast? Just doing 10–15 min discovery chats."*
4. **Supabase (Docs/DevRel Lead — verify name):** *"Hi {Name} — impressed by Supabase's `llms.txt`, `.md` guides, and Knowledge Base. With CLI v3 & community PRs moving fast, is catching stale flags or AI fluff taking real editor time? 10 min?"*
5. **PlanetScale (Ben Dicken — verify status):** *"Hi Ben — across Vitess/MySQL, Postgres, and `llms.txt`, is catching stale versions/feature claims in release notes a bottleneck today? Building a tiny spec-grounded PR linter — 10 min?"*
6. **Neon:** *"Hi {Name} — with Postgres 18/19 and `neonctl` shipping so fast, do release notes eat much manual fact-checking time? Open to a quick 10-min chat?"*
7. **Turso:** *"Hi {Name} — following the Rust rewrite & MVCC Beta updates. Do beta caveats ever drift into GA-sounding copy in drafts? 10-min discovery chat?"*
8. **Sentry:** *"Hi {Name} — saw `sentry-docs` and `PIChef`. Do your docs editors deal with hype drift or unsupported claims in fast PRs? 10 min sometime?"*
9. **ClickHouse:** *"Hi {Name} — ClickHouse posts are heavily benchmark-driven. Is flagging unsupported `%` claims pre-review useful or already solved? 10 min?"*
10. **Honeycomb:** *"Hi {Name} — appreciated Honeycomb's post on higher AI-assisted PR volume. Did that add review load for docs/changelog editors too? 10 min?"*
11. **Mintlify:** *"Hi {Name} — Mintlify Agent drafts docs from PRs brilliantly. Curious whether customers ask for fact-contradiction & brand-voice gates on top of generated PRs — open to a 15-min swap?"*
12. **Fern:** *"Hi {Name} — huge fan of OpenAPI-to-SDK docs. Do teams ever ask to enforce prose tone & caveat accuracy alongside generated API specs? Quick 15-min chat?"*
13. **ReadMe:** *"Hi {Name} — saw Agent Owlbert auditing docs! Curious where technical teams still struggle with spec-vs-draft contradictions or voice drift — 15 min?"*
14. **Modal:** *"Hi {Name} — GPU/latency launch copy is brutal when one number drifts. How do you verify numbers against specs before publishing? 10 min?"*
15. **Railway:** *"Hi {Name} — Railway ships changelogs constantly. Is keeping limits/timeouts aligned with engineering specs manual today? 10 min?"*
16. **Render:** *"Hi {Name} — do AI-assisted release notes or guides ever invent unsupported flags or SLA phrasing before review? Quick 10-min chat?"*
17. **Linear:** *"Hi {Name} — Linear's changelog restraint stands out. Do editors use any automated checks to keep hype out, or strictly manual? 10 min?"*
18. **Warp:** *"Hi {Name} — shipping AI terminal features fast makes calm, honest wording hard. Curious how Warp reviews launch drafts for hype & accuracy — 10 min?"*
19. **Dagger:** *"Hi {Name} — dev-first teams hate bloated SaaS. Would a 6 ms GitHub Action checking docs accuracy & voice actually earn a spot in CI? 10 min?"*
20. **Axiom:** *"Hi {Name} — retention/throughput tiers change often. Curious how Axiom catches stale numbers across docs before merge — 10 min?"*
