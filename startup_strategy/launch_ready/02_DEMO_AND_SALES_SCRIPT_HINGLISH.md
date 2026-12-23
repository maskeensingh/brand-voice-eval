# Five-Minute Live Demo Script & Hinglish Sales Call Playbook

> **Rule:** Keep **internal coaching in Hinglish** so it feels natural to you; keep **all customer-facing sentences in crisp, professional English**. Zero fake claims, zero fake live retraining, zero fake testimonials.

---

## Part A — Polished 5-Minute Live Product Demo (Exact Verified Outputs!)

### Setup (Run 2 Minutes Before Call)
```bash
.venv/bin/python -m voiceqa.cli serve
```
Open **`http://127.0.0.1:8000`** in Chrome (zoom `110%` for screen share). Close extra tabs.

### Exact Demo Inputs (Copy-Paste Ready — Verified Live `OVERALL: 2.01`)
- **Brand dropdown:** `Meridian Cloud (v1.0.0)`
- **Candidate draft:**
  ```text
  In today's fast-paced world, we are thrilled to announce that Meridian Collector seamlessly unlocks a 128 MB ring buffer with zero downsides! It also cuts alert latency by 60% and is HIPAA certified.
  ```
- **Supporting source facts:**
  ```text
  Meridian Collector defaults to a 64 MB in-memory ring buffer.
  When full, oldest low-priority spans drop to protect ingestion.
  ```

### Word-for-Word 5-Minute Speaking Script

- **[0:00–0:45] Scene 1 — Approved Facts & Brand Rules (`Brand Config` tab)**
  > *"First, everything starts from your approved rules — not a vague mega-prompt. Here's a fictional demo brand, Meridian Cloud. It lists exact approved terminology, prohibited hype words like `seamlessly` and `zero downsides`, and versioned rubric thresholds. You can also upload Markdown release specs under Approved Reference Material."*

- **[0:45–1:45] Scene 2 — Realistic AI Draft (`Linter` tab)**
  > *"Now imagine an AI coding tool or content agent drafts this changelog snippet from our release notes. Look closely: our approved spec says **64 MB** ring buffer and warns that oldest spans drop when full. The draft casually writes **128 MB**, adds **zero downsides**, invents **60% latency reduction**, and says **HIPAA certified**."*

- **[1:45–3:00] Scene 3 — Factual Contradiction + Evidence + Policy Flags (Click `Evaluate Draft`)**
  > *"In a few milliseconds, VoiceQA returns **`BLOCKED`** — score `2.01`. Look at the three distinct things it separates:"*
  > 1. *"Red error — **`128 MB` is Contradicted**, and it quotes the exact approved source line: `'Meridian Collector defaults to a 64 MB in-memory ring buffer.'`"*
  > 2. *"Yellow warnings — **`60%`** and **`HIPAA certified`** are labeled **Unverified (insufficient evidence)**, NOT falsely called lies. It just asks the reviewer to attach proof or remove them."*
  > 3. *"Brand policy errors — **`seamlessly`**, **`unlocks`**, and **`zero downsides`** are caught deterministically, plus filler opener `'in today's fast-paced'` and exclamation mark."*

- **[3:00–3:45] Scene 4 — Manual vs Automated Correction (Scroll to `Before vs After`)**
  > *"Let me be 100% transparent here. Our **local deterministic cleaner** only strips filler openers and exclamation marks — it does **not** silently rewrite your factual claims. In this local MVP, **factual fixes stay manual (reviewer-approved)** unless you connect an approved LLM provider. That's deliberate: we never silently alter a technical spec."*

- **[3:45–4:25] Scene 5 — Exportable Evaluation Assets (Click `Export .md`)**
  > *"Every run exports a traceable Markdown or JSON review report (`meridian-cloud-review.md`) with SHA256 draft metadata, exact source citations, violations, and limitations — ready to paste into a PR or compliance archive. The same engine runs as a CLI or GitHub Action in CI."*

- **[4:25–5:00] Scene 6 — Future Ownership Loop (Explicitly Labeled *Planned*)**
  > *"Where this is going long-term — and to be clear, the automated retraining UI is **planned, NOT built yet** — is that every edit your team makes becomes a versioned, customer-owned evaluation example and, only when benchmarks prove it beats prompting, an optional open-weight adapter. Today, our clean local test showed strong prompting actually tied a small 28-pair LoRA (`4.66` vs `4.66`), so we lead with deterministic QA + owned eval sets first. Also note: today this runs **locally only** (`auth_enabled: false`) — no sensitive customer docs go to a public server."*

### 60-Second Backup Screen Recording (Honest Tool Note)
- `ffmpeg` is **not** installed locally right now, and macOS `/usr/sbin/screencapture` interactive video requires your manual click (`Cmd + Shift + 5`).
- **Exact 60s Backup Recording Steps (do once today, 2 minutes):**
  1. Start `.venv/bin/python -m voiceqa.cli serve` and open `http://127.0.0.1:8000`.
  2. Press **`Cmd + Shift + 5`** → **Record Selected Portion** (frame the browser window).
  3. Paste the exact Meridian Cloud draft & facts above → click **Evaluate Draft** → highlight `128 MB` vs `64 MB` quote → click **Export .md** → stop recording (saves `.mov` to Desktop).
  4. Optional later (free): `brew install ffmpeg` only if you want `.mov → .mp4` compression for LinkedIn.

---

## Part B — Sales Call Coaching (Hinglish) + Exact Customer-Facing Lines (English)

> **Golden Mindset (Hinglish):** Bhai, call pe *sell* mat karna first 12 minutes! Pitch pehle maara toh founder/DevRel turant defensive ho jayega. Sirf unka actual workflow samjho, unke muh se pain + time loss nikalo, phir chhota sa relevant demo dikhao.

### 1. Introduction (Minutes 0–2)
- **Hinglish coaching:** Relaxed tone rakho, honest raho ki early-stage open-source tool bana rahe ho aur unse seekhna hai — koi false enterprise brag nahi!
- **Say (English):**
  > *"Thanks for making 15 minutes, [Name]. I'm building an open-source PR check for technical docs called VoiceQA. I'm not here to pitch you a big platform — I'd genuinely love to understand how your team reviews AI-assisted docs or changelog PRs today, and if it's relevant, show a 3-minute local demo."*

### 2. Problem Discovery (Minutes 2–8)
- **Hinglish coaching:** Past behavior puchho (*"last time kab hua?"*), hypothetical mat puchho (*"kya aap buy karoge?"*). Bolna kam, sunna 70%!
- **Say (English):**
  > - *"Walk me through the last doc or changelog PR that went live — who drafted it and who reviewed it?"*
  > - *"Where do engineers or writers use Claude, Cursor, or doc agents in that flow?"*
  > - *"Think back to the last month: did anything slip into a draft that was outdated, slightly off on a number/limit, or sounded too much like AI marketing copy?"*
  > - *"What happened when someone caught it — how long did fixing it take, and where did that feedback go?"*

### 3. Quantifying the Problem (Minutes 8–12)
- **Hinglish coaching:** Ye 4 numbers chup-chaap note karo aur call ke baad `founder_dashboard.html` ke ROI Calculator mein daalo!
- **Say (English):**
  > - *"Roughly how many docs, guides, or changelog entries does your team ship in a month?"*
  > - *"On average, how many minutes does review/editing take per PR before you trust it?"*
  > - *"Have you had even one or two public accuracy issues this year that caused rework, support confusion, or embarrassment?"*
  > - *"What tools are you already paying for in this workflow — Grammarly, Vale, Mintlify, Writer, or internal scripts?"*

### 4. Product Explanation (30 seconds, BEFORE Demo!)
- **Hinglish coaching:** Jargon mat bolna (`LoRA`, `QLoRA`, `quantization`, `4-gram` — BILKUL NAHI unless CTO khud puchhe!). Seedha value bolo.
- **Say (English):**
  > *"What you just described is basically what VoiceQA does: it sits next to your Markdown drafts and approved release specs, blocks deterministic hype words and exact factual contradictions with quoted evidence, and exports an audit report — running locally or in your private GitHub Actions."*

### 5. Live Demo (Minutes 12–16)
- **Hinglish coaching:** Sirf *relevant* part dikhao (Part A above — 3–4 min tight rakho!). Agar unhone kaha *"compliance risk"*, toh `HIPAA` unverified highlight karo; agar *"number drift"*, toh `128 MB vs 64 MB` highlight karo!

### 6. Pricing Discussion (Minutes 16–18)
- **Hinglish coaching:** Old `$4,000` **MAT** bolna! Direct aur low-friction Founding Pilot offer bolo — *"hypothesis test"* tone rakho, desperate mat lago.
- **Say (English):**
  > *"Before asking anyone to pay, I'm offering a free 3-doc audit on public docs. If it catches real issues you care about, we're running a lightweight **2-week Founding Pilot for $249** (first 5 teams, runs locally or in your private CI, no auto-renewal). After that, teams that want continuous PR checks would sit around **$149/month** — though honestly we're still validating that pricing with our first partners. Does that feel reasonable relative to the review time you just mentioned, or way off?"*

### 7. Objection Handling (Exact Short Replies)
- **Hinglish coaching:** Har objection pe argue mat karo — *agree, reframe honestly, ask 1 question back!*
- ***"Why not just use Claude/ChatGPT with a better prompt?"***
  > *"Prompts work great for drafting — our own fair test showed strong prompting tied a small fine-tuned model! The gap is enforcement: prompts aren't deterministic CI gates, they drift across model updates, and they don't leave an auditable citation report tied to your release spec."*
- ***"We already use Vale / Grammarly."***
  > *"Vale is awesome for style/spelling and Grammarly for grammar — we don't replace them. Neither compares a drafted `128 MB` or `exactly-once` claim against your approved release note bullet and quotes the exact contradiction."*
- ***"Security won't let us upload private docs to an unknown startup."***
  > *"Totally fair — honestly, I wouldn't upload private docs to our unhosted MVP either! It runs 100% locally or inside your own GitHub Actions runner today with zero data leaving your environment."*
- ***"I don't have budget / time right now."***
  > *"No problem at all. Would it help if I ran the free audit on 3 public pages and sent you a 1-page Markdown report asynchronously — zero setup, zero commitment?"*

### 8. Closing the Conversation (Minutes 18–20)
- **Hinglish coaching:** Clear next step lock karo call khatam hone se pehle! *"I'll follow up"* vague hai — exact day + deliverable bolo.
- **Say (English):**
  > - **If strong pain:** *"Let's make this concrete: send me 3 public or non-confidential Markdown docs plus their release-note bullets by [Day]. I'll run the free audit and send back the `.md` report within 48 hours. If it catches things worth stopping in CI, we can kick off the 2-week `$249` pilot next week. Fair?"*
  > - **If weak pain:** *"Super helpful — sounds like docs review isn't a burning issue for you right now, and I really appreciate the honesty. Is there another team (support, sales-eng, compliance) where AI-drafted errors hurt way more?"*
