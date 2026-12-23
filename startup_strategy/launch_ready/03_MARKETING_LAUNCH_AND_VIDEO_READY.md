# Marketing Launch Assets & Verified Claude Video Execution Prompt

All claims below have been **checked against actual repo code & test outputs (`2026-12-23`)**:
- Tests passing: **`41/41`** (`40/40` pure-Python in `1.14s` + `1/1` MLX export in `0.017s`).
- Deterministic speed: **`5.2–8.2 ms/doc`** on 4 unseen synthetic Markdown docs (`EXP-008`).
- Legacy leak caught: **`185` errors** (`174/189` exact prompt-to-target copies in archived Dec 16 run).
- Fair 3-way held-out test (`n=12`, synthetic `meridian-cloud`): strong prompting **`4.66`** tied 28-pair LoRA **`4.66`** (`mean_fact_4gram`: `0.290` vs `0.765`).
- Meridian Cloud live demo verified: **`OVERALL 2.01`** · prohibited: `seamlessly`, `unlocks`, `zero downsides` · `128 MB` → `Contradicted` (quotes `64 MB`) · `60%` & `HIPAA certified` → `Unverified (insufficient evidence)`.
- Security posture: **`auth_enabled: false`** default — local-only / private CI runner.
- Human judge calibration: **PENDING** (not claimed!). Real paying customers: **0** (not claimed!).

---

## 1. LinkedIn Post #1 (Ready to Publish — Honest Build-in-Public Hook)

```text
Our first fine-tuned brand-voice model looked amazing in the metrics.

Then I audited the dataset — and found 185 data-leakage errors.
174 out of 189 "training" pairs had literally copied the answer into the prompt.
The old eval also compared temperature 0 vs 0.7 and rewarded style over facts.

I threw out those claims, archived the broken runs, and rebuilt from scratch:
→ 48 clean original MIT rows (zero leaks, 4-gram overlap 0.04)
→ Fair 3-way held-out benchmark (same facts, same temp=0, same seed)
→ Deterministic factuality + brand-policy linter that quotes exact source lines

The result surprised me:
Strong prompting tied our small 28-pair LoRA (4.66 vs 4.66), while the LoRA copied input bullets 2.6× more heavily (0.765 vs 0.290).

So we stopped selling "fine-tune your own 7B model."
Instead we built VoiceQA — an MIT open-source PR check that sits next to your Markdown docs and release notes, catches exact contradictions (like 128 MB vs 64 MB), flags hype buzzwords, and marks unverified claims instead of falsely calling them lies.

41/41 tests green. Runs locally in milliseconds. Zero customer data leaves your machine.

If your team ships technical docs or changelogs with Claude/Cursor/doc agents:
Comment "AUDIT" or DM me 3 public doc URLs — I'll run a free VoiceQA audit and send back the honest Markdown report (even if it comes back completely clean).

#DevTools #TechnicalWriting #LLM #OpenSource #BuildInPublic
```
*(Attach screenshot: `startup_strategy/assets/voiceqa_dashboard_home.png` or your 60s QuickTime clip!)*

---

## 2. X / Twitter Post #1 (Ready to Publish)

```text
Built a brand-voice LoRA that "beat" the baseline.
Audited it → 174/189 training prompts leaked the target answer.

Rebuilt clean + ran a fair 3-way eval:
Prompted 7B tied small LoRA (4.66 vs 4.66) without copying bullets (0.29 vs 0.77).

So now we lead with deterministic docs QA first (VoiceQA, MIT):
- quotes exact contradictions (128 MB vs 64 MB)
- flags unverified stats instead of guessing
- runs locally in ~6ms/doc

Drop 3 public docs/changelogs → free honest audit report.
```

---

## 3. Founder Profile Description (LinkedIn Headline + About / X Bio)

- **LinkedIn Headline:** `Building VoiceQA (MIT open-source) — Deterministic Factuality & Brand-Voice QA for Technical Docs PRs`
- **X Bio:** `Solo founder building VoiceQA (MIT) — catch factual contradictions & AI fluff in docs PRs before merge. Runs locally. Publishing our wins AND failed evals.`
- **Short LinkedIn About:**
  > I'm building VoiceQA — an open-source, local-first PR check that compares AI-assisted technical docs and changelogs against approved release specs. Instead of selling black-box fine-tuning hype, we publish honest benchmarks (including the 185 data-leakage errors we caught in our own first prototype), run deterministic checks in ~6 ms/doc, and keep evaluation datasets owned by the customer. Currently interviewing Docs, DevRel, and Content leads — happy to run a free audit on 3 public docs anytime.

---

## 4. Landing Page Hero & Free-Audit CTA (Claim-Checked)

- **Headline:** *Stop fixing the same AI mistakes in every docs PR.*
- **Subheadline:** *VoiceQA checks Markdown drafts next to approved release notes — catching hype buzzwords, quoting exact factual contradictions (`128 MB` vs `64 MB`), and exporting audit reports you own.*
- **Primary CTA:** **Get a Free 3-Doc Audit** *(no call required — send 3 public URLs + optional release bullets)*
- **Secondary CTA:** **View Open-Source Repo (MIT)**
- **Honest Trust Bar:** *`41/41` tests passing · `5.2–8.2 ms/doc` deterministic checks · Runs locally or in private GitHub Actions · Early local MVP (not hosted yet)*

---

## 5. Ready Real Screenshots & Claude Code Video Execution

### Real Screenshots Already Captured in `startup_strategy/assets/`
- [voiceqa_dashboard_home.png](file:///Users/maskeensingh/brand-voice-eval/startup_strategy/assets/voiceqa_dashboard_home.png) (`1440×960`, 107 KB — live Linter screen from `http://127.0.0.1:8765/`)
- [founder_dashboard.png](file:///Users/maskeensingh/brand-voice-eval/startup_strategy/assets/founder_dashboard.png) (`1440×1200`, 267 KB — offline Founder Operating Dashboard)

### Local Video Tooling Check (Verified)
- `node`: installed (`/opt/homebrew/bin/node`)
- `npx`: installed (`/opt/homebrew/bin/npx`)
- `ffmpeg`: **NOT installed** on this Mac (`ffmpeg not found`).
- **Therefore:** Video rendering cannot finish end-to-end inside this session until you install `ffmpeg` and run Remotion in Claude Code.

### Exact Commands for You to Run Locally in Claude Code
```bash
# 1. Install free ffmpeg (only needed for audio normalization / mp4 post-processing)
brew install ffmpeg

# 2. Create a clean video workspace OUTSIDE this repo (keeps Git lean!)
mkdir -p ~/voiceqa-video/public/screenshots
cp ~/brand-voice-eval/startup_strategy/assets/voiceqa_dashboard_home.png ~/voiceqa-video/public/screenshots/
cp ~/brand-voice-eval/startup_strategy/assets/founder_dashboard.png ~/voiceqa-video/public/screenshots/

# 3. Launch Claude Code inside ~/voiceqa-video and paste the prompt from:
#    ~/brand-voice-eval/startup_strategy/19_CLAUDE_VIDEO_IMPLEMENTATION_PROMPT.md
cd ~/voiceqa-video && claude
```
**One addendum to paste right under the prompt in Claude Code:**
```text
Use the real screenshots already placed in public/screenshots/:
- voiceqa_dashboard_home.png (actual local VoiceQA Linter UI)
- founder_dashboard.png (optional quick B-roll, or keep video 100% product-focused)
Label every screenshot clearly as "Local MVP v0.1 · Meridian Cloud (synthetic demo)".
Do NOT invent a live evaluated screenshot claim — recreate the evaluated result card accurately using these exact verified outputs:
  Overall 2.01 | Voice 2.33 | Factuality 1.25 | PASSED: False
  Prohibited: "seamlessly", "unlocks", "zero downsides"
  Contradicted: "128 MB" -> quotes "Meridian Collector defaults to a 64 MB in-memory ring buffer."
  Unverified: "HIPAA certified", "cuts alert latency by 60%"
```
