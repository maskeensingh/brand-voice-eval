# 17 — Landing Page Strategy & Actual Copy (Zero Fake Metrics/Logos)

## 1. Three Positioning Variants Evaluated

| Variant | Headline | Best Audience | Verdict |
|---|---|---|---|
| **A. Own Your Intelligence** | *"Own your company's AI intelligence."* | CTOs / VCs / YC W27 narrative | Great for **vision/YC**, slightly abstract for a Docs Lead today |
| **B. Expertise → Improving AI** | *"Turn your team's expertise into AI that improves."* | Heads of AI / Ops (Stage B/C) | Strong mid-term SaaS pitch |
| **C. Stop Repeating Mistakes** | **"Stop fixing the same AI mistakes in every docs PR."** | **Docs Leads / DevRel / Content Leads (Stage A ICP)** | **WINNER for initial landing page!** Concrete, immediate pain. |

*(Use **C** as the primary Hero headline and **A** as the supporting/vision framing underneath!)*

---

## 2. Complete Landing Page Copy

### Hero Section
- **Headline:** Stop fixing the same AI mistakes in every docs PR.
- **Subheadline:** VoiceQA reads your Markdown drafts next to approved release notes — blocking hype buzzwords, quoting exact factual contradictions (`128 MB` vs `64 MB`), and turning your team's edits into owned eval assets.
- **Primary CTA:** **Get a Free 3-Doc Audit**
- **Secondary CTA:** **View Open-Source Repo (MIT)**
- **Trust note (honest):** *Runs locally or in your private GitHub Actions. No customer data sent to third-party training.*

### Problem Section
- Generating a draft takes 5 seconds. Verifying it doesn't say *"seamlessly unlocks"* or quietly change `64 MB` to `128 MB` takes 10 minutes of senior-engineer time.
- Generic prompts drift silently when models update. And every manual fix dies inside one closed PR.

### How It Works (3 Steps)
1. **Define your rules** — Load approved terminology, prohibited marketing words, and release-spec bullets (`brand.yaml`).
2. **Check every PR automatically** — Block deterministic errors only; warn conservatively on unverified stats or compliance claims.
3. **Export & own everything** — Download `.md`/`.json` audit reports, golden eval suites, and versioned datasets you control.

### Measured Internal Benchmark Results (Transparent — Clearly Labeled Synthetic!)
- `41/41` automated tests passing; `5.2–8.2 ms` per multi-section Markdown document (deterministic checks).
- Caught `185` data-leakage errors in our own earlier prototype pipeline (we publish our failures openly!).
- On our fair 3-way held-out test (`n=12`, synthetic Meridian Cloud brand), strong prompting tied a small 28-pair LoRA (`4.66` vs `4.66`) while the LoRA copied input bullets (`0.765` vs `0.290`) — which is why we recommend prompting + QA first, fine-tuning only when proven.

### Ownership & Portability
- You own **100%** of your brand configs, rubrics, evaluation datasets, human ratings, and exported reports.
- Works alongside Claude, ChatGPT, Cursor, or local open-weight models (no vendor lock-in).

### Pricing (Founding Customer Hypothesis)
- **Free:** 3-doc public audit.
- **`$99`:** Diagnostic pack (10 docs + starter `brand.yaml`).
- **`$249`:** Founding 2-Week Pilot (first 5 teams, no auto-renewal, local or private CI).
- **`$149/mo`:** Starter Recurring PR Gate (after pilot).
- **`$499+/mo`:** Custom model/private deployment (only when evals prove ROI).

### Security & Data Handling
- Currently **local-only / private CI runner** (`auth_enabled: false` by default; optional single-key bearer auth + rate limit + 1 MB cap for local tests). Do not upload sensitive PII to a hosted instance until our published security checklist is complete.

### FAQ
- *Do we have to stop using Claude/Cursor?* No — keep drafting with them; run VoiceQA as your PR check.
- *Will it block PRs on noisy AI opinions?* No — blocks only high-confidence deterministic errors by default.
- *Is it a finished enterprise SaaS?* No — early local MVP built transparently with founding partners.

### Founder Note
*"Hi — I'm a solo technical founder building VoiceQA after realizing our own first fine-tuning demo was broken by data leakage and uncalibrated scores. I'm keeping everything honest, local-first, and open-source while partnering with our first 5 teams."*

### Final CTA
**Send 3 public docs or changelogs for a free audit — no call required.**
