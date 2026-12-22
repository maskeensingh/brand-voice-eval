# Five-Minute Live Product Demo (Reproducible Local Script)

Run locally (no cloud keys, no internet, `$0` spend):

```bash
.venv/bin/python -m voiceqa.cli serve
```

Open **`http://127.0.0.1:8000`**.

---

## Step-by-Step Walkthrough (Buyer-Friendly)

1. **Minute 0:00–0:45 — Create / Inspect Brand Profile (`Brand Config` tab)**
   - Switch between **Meridian Cloud** and **Northstar API Gateway** in the top-right dropdown.
   - Show the plain-English **Approved Terminology** vs. **Prohibited Marketing Terms** rules.
   - *(Optional live onboarding)* Fill in a quick brand slug (`demo-corp`), name, and prohibited words → click **Save Brand Profile**.

2. **Minute 0:45–1:30 — Upload Approved Source Material (`Brand Config` tab)**
   - Click **Upload Reference (.md/.txt)** and upload any short release spec (e.g., `brands/meridian-cloud/docs/tail-sampling.md`).
   - Show it appears immediately under **Approved Reference Material** (tenant-scoped, ≤512 KB, traversal-safe).

3. **Minute 1:30–2:30 — Catch a Subtle Factual Contradiction + Voice Hype (`Linter` tab)**
   - Select **Meridian Cloud**, paste this realistic AI-generated draft:
     > `In today's fast-paced world, we are thrilled to announce that Meridian Collector seamlessly unlocks a 128 MB ring buffer with zero downsides! It also cuts alert latency by 60% and is HIPAA certified.`
   - Paste these supporting facts (one per line):
     > `Meridian Collector defaults to a 64 MB in-memory ring buffer.`
     > `When full, oldest low-priority spans drop to protect ingestion.`
   - Click **Evaluate Draft**. Point out:
     - **`BLOCKED`** verdict (prohibited terms: `seamlessly`, `unlocks`, `zero downsides`).
     - **`128 MB`** → **`Contradicted`** with **exact source quote** (`"Meridian Collector defaults to a 64 MB in-memory ring buffer."`).
     - **`60%`** and **`HIPAA certified`** → **`Unverified (insufficient evidence)`** — *NOT falsely accused as lies, just flagged for evidence!*

4. **Minute 2:30–3:30 — Suggested Correction & Before-vs-After**
   - Scroll to **Before vs. After** comparison card.
   - Be **100% honest**: note the local deterministic cleaner strips hype openers/exclamation marks only; plug in an approved LLM provider for full fact-grounded rewriting.

5. **Minute 3:30–4:15 — Export Audit Report**
   - Click **Export .md** (downloads `meridian-cloud-review.md` containing SHA256 draft metadata, verdict, evidence citation table, violations, and limitations).

6. **Minute 4:15–5:00 — CI Gate & Scientific Honesty (`Benchmarks` + `Blind Review` tabs)**
   - Show the **36-case + 24-case** validation results and be upfront: *synthetic tests only; we never claim production accuracy without customer pilot data, and judge scores remain labeled uncalibrated until two humans rate them.*
   - Mention local-only security posture (`auth_enabled: false`) — safe for local pilots or private customer GitHub Actions runners today.
