# Final Demo Modes & 5 Short Outreach Messages (<120 Words Each)

**Updated:** 2026-12-23 (post factuality bug fixes — `53/53` tests passing; `false_supported_rate = 0/7` on untouched synthetic `heldout_factuality_v3`).
**Strict rules:** No messages sent. Unverified claims are **never** described as false. Automated factual rewriting and continuous retraining are **explicitly NOT implemented yet**.

---

## Part 1 — Exact Terminal Commands

```bash
# Start local dashboard (no cloud keys, zero spend, local-only)
cd ~/brand-voice-eval
.venv/bin/python -m voiceqa.cli serve
# Open http://127.0.0.1:8000

# Optional CLI mode for interactive public Markdown doc check
.venv/bin/python -m voiceqa.cli lint --brand northstar-api --input /path/to/public_doc.md --facts /path/to/facts.txt
```

---

## Part 2 — Three Verified Customer Demo Modes

### Mode 1: 60-Second Product Overview
- **Brand:** `Northstar API Gateway` (shows all 4 distinct labels live!)
- **Paste draft:**
  `In today's fast-paced API world, Northstar seamlessly delivers webhooks up to 128 MB with guaranteed zero downtime and full HIPAA certification out of the box.`
- **Paste facts:**
  ```text
  Northstar enforces a maximum webhook payload size of 64 MB per HTTP POST request.
  Northstar provides at-least-once webhook delivery and does not support exactly-once delivery.
  Northstar does not claim HIPAA certification on the standard self-serve tier.
  ```
- **Disallowed claims:** `zero downtime`
- **Word-for-word 60s script:**
  > *"When AI tools draft docs, two mistakes slip through review: hype filler and subtle spec drift. Watch VoiceQA evaluate this Northstar changelog against three approved facts. In milliseconds, it returns **`BLOCKED` (`2.25`)** with four distinct categories: **`zero downtime`** is a **Policy Violation** — notice it does **not** cite an unrelated fact. **`HIPAA certification`** is **Contradicted**, quoting fact #3 (`'does not claim HIPAA certification'`). **`128 MB`** is **Contradicted**, quoting fact #1 (`'maximum webhook payload size of 64 MB'`). And **`guaranteed`** is flagged **Unverified**, not falsely called a lie. Detection is automated; factual fixes stay manual and reviewer-approved. You export the `.md` audit report right here and keep everything locally."*

### Mode 2: Five-Minute Sales Demonstration (Meridian Cloud + Northstar API)
1. **`0:00–0:45` — Rules (`Brand Config` tab):** Switch between `Meridian Cloud` and `Northstar API Gateway`. Show approved terms, prohibited buzzwords, and versioned thresholds.
2. **`0:45–1:45` — Meridian Cloud Demo (`Linter` tab):**
   - Draft: `In today's fast-paced world, we are thrilled to announce that Meridian Collector seamlessly unlocks a 128 MB ring buffer with zero downsides! It also cuts alert latency by 60% and is HIPAA certified.`
   - Facts: `Meridian Collector defaults to a 64 MB in-memory ring buffer.` / `When full, oldest low-priority spans drop to protect ingestion.`
   - Script: *"Score **`2.01`** — `128 MB` is **Contradicted** quoting `'64 MB'`. `60%` and `HIPAA certified` are **Unverified (insufficient evidence)** — never falsely called lies. `seamlessly`, `unlocks`, `zero downsides` hit deterministic policy rules."*
3. **`1:45–3:00` — Northstar API Demo (Negation + Policy Isolation):**
   - Run Mode 1 payload above (`OVERALL: 2.25`).
   - Script: *"Notice two hard edge cases: a negative fact (`'does not claim HIPAA certification'`) properly **contradicts** a positive claim instead of falsely supporting it, and the forbidden `'zero downtime'` policy violation stays cleanly separate with **zero unrelated citations**."*
4. **`3:00–3:45` — Automated Detection vs Manual Correction:**
   - Scroll to **Before vs After**.
   - Script: *"To be upfront: our local rule cleaner only removes filler openers and exclamation marks. It does **not** automatically rewrite factual claims — factual edits stay manual so nothing changes silently."*
5. **`3:45–4:25` — Export Assets:** Click **Export .md** (downloads `meridian-cloud-review.md` `4,512` B / `northstar-api-review.md` `3,927` B with SHA256 draft hash and exact citations).
6. **`4:25–5:00` — Honest Roadmap & Limits:**
   - Script: *"Long-term, teams keep reusable eval sets and can feed reviewed edits into continuous model improvement — **that automated retraining loop is planned, NOT built today**. Currently this runs locally only (`auth_enabled: false`) with synthetic tests (`53/53` passing, `0/7` false-supported on our small held-out set; human judge calibration pending). Next step is simply a free 3-doc public audit to see if this helps your real workflow."*

### Mode 3: Interactive Live Customer Demo (Public Docs Only!)
- **Hard rule:** Ask ONLY for **publicly accessible** Markdown/docs URLs or non-sensitive release bullets — **never** private/PII content.
- **Steps (2 minutes):**
  1. `Brand Config` → create temporary brand (`prospect-demo`) with 3–5 terms from their public style guide.
  2. `Linter` → paste 1–2 paragraphs from their public docs + 2–3 exact spec lines from their changelog/docs.
  3. Click `Evaluate Draft` → show **honestly** whether the doc comes back clean, flags unverified claims (NOT lies!), or catches a mismatch.
  4. Click `Export .md` and share the file on the call.

---

## Part 3 — Final Five Outreach Messages (All Verified <120 Words, Zero Paid Pitch!)

### 1. PostHog — Ian Vanagas (`ianvanagas.com`) · *78 words*
> Hi Ian — read PostHog's handbook on pairing an Inkeep content-writer agent with engineer review so docs avoid AI filler. I checked 3 public pages (`wizard-and-docs`, `content`, `getting-started/install`): super clean, only `"world-class"` in the handbook goal triggered a strict buzzword list. I built VoiceQA (MIT open-source, runs locally) to catch factual contradictions against release specs and hype words before review. Open to a free 3-doc audit or a 15-min chat on how you review agent-drafted PRs?

### 2. Chainguard — Kalle Westerling (`westerling.nu`) · *84 words*
> Hi Kalle — saw Chainguard ships FIPS/FedRAMP docs alongside hosted MCP doc servers for AI tools. I ran a neutral local check on 3 public pages (`overview`, `fips-images`, `getting-started`): zero hype fluff, and it cleanly surfaced `~70%` / `70-85%` reduction stats, `zero-CVE`, and `FedRAMP`/`PCI DSS`/`SOC 2` as *unverified* (not false) without an attached attestation doc. Curious how your DevRel team verifies compliance wording on fast PRs? Happy to share the `.md` audit or do a 15-min discovery chat.

### 3. Temporal — Angela Zhou (`temporal.io/blog`) · *74 words*
> Hi Angela — admire Temporal's multi-SDK curriculum (especially rolling out .NET alongside Go/TS/Python/Java). Being totally honest: my open-source docs checker (VoiceQA) scanned `retry-policies`, `workflows`, and `activities` and found zero hype words or unverified claims — genuinely spotless docs. I'm researching whether keeping exact defaults consistent across 5 SDK tutorials becomes painful as AI tools help draft updates. Open to a quick 15-min discovery chat (or free audit on 3 newer tutorials)?

### 4. Supabase — Craig Cannon (`github.com/craigcannon`, Head of DevRel & Marketing) · *82 words*
> Hi Craig — noticed Supabase runs Docs Weeks plus `llms.txt`, `.md` guides, and `ai-prompts` so coding agents stay accurate. I ran a neutral local pass on 3 public pages (`llms.txt`, `guides/platform`, `ai-prompts`): zero marketing fluff. On `guides/platform`, `HIPAA`, `GDPR`, and `SOC 2` surfaced only as *unverified* (not false) because no attestation doc was attached. Happy to send the free `.md` audit report or grab 15 min to learn how you QA high-velocity doc PRs?

### 5. PlanetScale — Ben Dicken (`benjdd.com` — verify live LinkedIn status first!) · *82 words*
> Hi Ben — great seeing PlanetScale expand across both Vitess and Postgres with `/docs/llms.txt` and an AI docs assistant. I ran a neutral pass on 3 public pages (`branching`, `postgres`, `deploy-requests`): zero hype words, just 3 `zero-downtime` / `zero downtime` mentions on Vitess pages worth keeping paired with exact plan/replica caveats (not flagging them as false). Would you be open to a free 3-doc audit or a 15-min chat on keeping Vitess vs Postgres docs aligned?
