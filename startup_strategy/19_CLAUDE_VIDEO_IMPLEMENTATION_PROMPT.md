# 19 — Final Claude Code Prompt: VoiceQA Explainer Video (Remotion + TS + FFmpeg)

> **Verified Accuracy Date:** 2026-12-23
> **Important Constraints:** Zero paid video/TTS APIs. Team ≤3 → free Remotion license tier. Never claim fine-tuning beats prompting, customer adoption, measured savings, or production-grade security.

Copy-paste the block below into **Claude Code** inside `~/voiceqa-video`:

```text
Build a polished, technical-startup explainer video for VoiceQA (an open-source,
local-first Brand Voice & Factuality QA tool for technical SaaS docs) using
Remotion + React + TypeScript + FFmpeg. No paid APIs, no fake customer logos,
no fake testimonials, no invented metrics.

### Required Video Outputs
1. 60-second primary explainer (landscape): out/voiceqa_60s_16x9.mp4 (1920x1080, 30 FPS, H.264 yuv420p, AAC 48kHz)
2. 60-second vertical social version:       out/voiceqa_60s_9x16.mp4 (1080x1920, 30 FPS, H.264 yuv420p, AAC 48kHz)
3. 15-second social media cut:              out/voiceqa_15s_16x9.mp4 (1920x1080, 30 FPS)
4. Standalone SRT captions:                 captions/voiceqa_60s.srt

### Visual Style & Real Screenshots
- Dark technical DevTools aesthetic matching the real product UI:
  bg #0F1419, surface #171E26, border #2C3846, text #E6EDF3,
  muted #93A4B5, accent #38BDF8, pass #22C55E, warn #F59E0B, fail #EF4444.
- Fonts: Inter (headings/UI) + JetBrains Mono (code/YAML/quotes) via @remotion/google-fonts.
- Crisp springs (damping: 18, stiffness: 120), subtle slide+fade transitions, high contrast (>=4.5:1), safe margins.
- Real screenshots available in public/screenshots/:
  - voiceqa_dashboard_home.png (actual local VoiceQA Linter UI, 1440x960)
  - founder_dashboard.png (optional quick B-roll, 1440x1200)
- Label every UI view clearly: "Local MVP v0.1 · Synthetic Demo (Northstar API)".

### Strictly Verified On-Screen Facts (Do NOT alter or exaggerate!)
- Northstar API synthetic demo input:
  Draft: "In today's fast-paced API world, Northstar seamlessly delivers webhooks up to 128 MB with guaranteed zero downtime and full HIPAA certification out of the box."
  Facts:
    1. "Northstar enforces a maximum webhook payload size of 64 MB per HTTP POST request."
    2. "Northstar provides at-least-once webhook delivery and does not support exactly-once delivery."
    3. "Northstar does not claim HIPAA certification on the standard self-serve tier."
  Disallowed claim: "zero downtime"
- Exact verified VoiceQA outputs (OVERALL: 2.25 | VOICE: 2.67 | FACTUALITY: 1.00 | BLOCKED):
  - Policy Violation: "zero downtime" (NO unrelated source citation!)
  - Contradicted: "HIPAA certification" -> quotes Fact #3: "does not claim HIPAA certification"
  - Contradicted: "128 MB" -> quotes Fact #1: "maximum webhook payload size of 64 MB"
  - Unverified (insufficient evidence): "guaranteed"
  - Prohibited terms: "seamlessly", "guaranteed"
- Verification stats (label clearly as "synthetic tests only"):
  "53/53 automated tests · 0/7 false-supported · 18/18 citations (held-out v3, n=20, 0.42 ms mean)"

### Required 5-Part Narrative (60s = 1800 frames @ 30 FPS)
- Scene 1 (0–210, 7s) — Hook & Problem:
  "AI-generated technical docs can ship repeated factual mistakes."
  Show rapid AI draft generating "128 MB", "zero downtime", "HIPAA certification".
- Scene 2 (210–570, 12s) — Grounded Evaluation:
  Feature real screenshot voiceqa_dashboard_home.png with subtle zoom/pan.
  "VoiceQA checks drafts against approved company knowledge — locally."
- Scene 3 (570–1140, 19s) — Contradictions + Exact Evidence:
  Clean recreated Northstar result cards revealing one by one:
  BLOCKED (2.25) -> Policy Violation ("zero downtime", no unrelated citation) ->
  Contradicted ("HIPAA certification" quoting Fact #3) ->
  Contradicted ("128 MB" quoting Fact #1) ->
  Unverified ("guaranteed" — insufficient evidence, NOT labeled false).
- Scene 4 (1140–1530, 13s) — Reusable Assets & Honest Future Direction:
  Three artifact cards: brand.yaml · eval_cases.jsonl · review_report.md
  Text: "Preserve reusable evaluation assets. Automated continuous model improvement is our future direction (planned, not built yet)."
- Scene 5 (1530–1800, 9s) — CTA:
  VoiceQA logo mark · "Stop shipping the same factual mistakes in docs PRs."
  "Request a free 3-doc public audit · MIT Open Source · Local-First"

### Forbidden Claims (NEVER show!)
- Do NOT say fine-tuning beats prompting.
- Do NOT show fake customer logos, testimonials, MRR, or "% time saved".
- Do NOT claim production-grade cloud security or automated factual rewriting.

### Audio Pipeline
- If public/voiceover.wav exists, use it and normalize to -16 LUFS via ffmpeg loudnorm.
- Otherwise generate a subtle Web-Audio ambient bed + clean UI tick SFX with burned-in captions so it reads clearly muted on LinkedIn/X.

### Commands & QA
1. npm install @remotion/google-fonts @remotion/cli lucide-react
2. npx remotion render src/index.ts VoiceQA60s out/voiceqa_60s_16x9.mp4
3. npx remotion render src/index.ts VoiceQA60sVertical out/voiceqa_60s_9x16.mp4
4. npx remotion render src/index.ts VoiceQA15s out/voiceqa_15s_16x9.mp4
5. Inspect 5 keyframe PNGs (one per scene) + ffprobe duration/resolution/FPS.
```

## Exact Commands for You to Run Locally

```bash
# 1. Install free ffmpeg (currently not installed on this Mac)
brew install ffmpeg

# 2. Set up isolated video directory outside this Git repo
mkdir -p ~/voiceqa-video/public/screenshots
cp ~/brand-voice-eval/startup_strategy/assets/voiceqa_dashboard_home.png ~/voiceqa-video/public/screenshots/
cp ~/brand-voice-eval/startup_strategy/assets/founder_dashboard.png ~/voiceqa-video/public/screenshots/

# 3. Initialize Remotion & launch Claude Code
cd ~/voiceqa-video
npx create-video@latest --blank .
claude
# Paste the prompt block above into Claude Code!
```
