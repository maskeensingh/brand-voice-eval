# Final Claude Code Implementation Prompt

Copy everything inside the fenced block below directly into **Claude Code** inside `~/voiceqa-video`:

```text
Build a polished, technical-startup explainer video for VoiceQA (MIT open-source,
local-first Brand Voice & Factuality QA for technical SaaS documentation) using
Remotion + React + TypeScript + FFmpeg. Zero paid video/TTS APIs. Zero fake logos,
testimonials, MRR charts, or invented metrics.

### Outputs
1. out/voiceqa_60s_16x9.mp4  (1920x1080, 30 FPS, 1800 frames, H.264 yuv420p, AAC 48kHz)
2. out/voiceqa_60s_9x16.mp4  (1080x1920, 30 FPS, 1800 frames, H.264 yuv420p, AAC 48kHz)
3. out/voiceqa_15s_16x9.mp4  (1920x1080, 30 FPS, 450 frames, H.264 yuv420p, AAC 48kHz)
4. Burned-in captions synced to public/04_CAPTIONS_60s.srt (also usable muted).

### Assets Already in public/screenshots/
- voiceqa_dashboard_home.png (actual local VoiceQA Linter UI, 1440x960)
- founder_dashboard.png (optional quick B-roll, 1440x1200)

### Brand Palette & Fonts
- bg: #0F1419 | surface: #171E26 | surfaceAlt: #1F2933 | border: #2C3846
- text: #E6EDF3 | muted: #93A4B5 | accent: #38BDF8
- pass: #22C55E | warn: #F59E0B | fail: #EF4444
- Fonts: Inter (headings/UI) + JetBrains Mono (code/quotes/YAML) via @remotion/google-fonts.
- Motion: spring({ damping: 18, stiffness: 120, mass: 0.9 }), subtle fade+translateY (16px->0),
  no bouncy cartoon motion. Margins: 96px (16:9), 72px (9:16). Contrast >= 4.5:1.

### Exact Verified Data (Do NOT change any number!)
Label every UI card clearly: "Local MVP v0.1 · Synthetic Demo (Northstar API)".
- Draft: "In today's fast-paced API world, Northstar seamlessly delivers webhooks up to 128 MB with guaranteed zero downtime and full HIPAA certification out of the box."
- Approved Facts:
  1. "Northstar enforces a maximum webhook payload size of 64 MB per HTTP POST request."
  2. "Northstar provides at-least-once webhook delivery and does not support exactly-once delivery."
  3. "Northstar does not claim HIPAA certification on the standard self-serve tier."
- Disallowed policy claim: "zero downtime"
- Verified Result (OVERALL 2.25 | VOICE 2.67 | FACTUALITY 1.00 | BLOCKED):
  - Policy Violation: "zero downtime" (NO unrelated source citation)
  - Contradicted: "HIPAA certification" -> Fact #3: "does not claim HIPAA certification on the standard self-serve tier."
  - Contradicted: "128 MB" -> Fact #1: "maximum webhook payload size of 64 MB per HTTP POST request."
  - Unverified (insufficient evidence): "guaranteed" (NOT labeled false)
  - Prohibited terms: "seamlessly", "guaranteed"
- Benchmark caption (labeled "synthetic tests only"):
  "53/53 tests · 0/7 false-supported · 18/18 citations · 0.42 ms mean"

### 60s Storyboard (VoiceQA60s & VoiceQA60sVertical)
- Scene 1 (0-210): Hook — "AI-generated technical docs can ship repeated factual mistakes." Animate draft tokens highlighting "128 MB", "zero downtime", "HIPAA certification".
- Scene 2 (210-570): Real UI — Display public/screenshots/voiceqa_dashboard_home.png inside a crisp macOS window frame with slow scale (1.0 -> 1.04). Label: "Evaluates drafts against approved company knowledge — locally."
- Scene 3 (570-1140): Evidence Reveal — Animate 4 stacked Northstar finding cards cleanly:
  1) BLOCKED badge (2.25)
  2) Policy Violation: "zero downtime" (no citation)
  3) Contradicted: "HIPAA certification" -> exact Fact #3 quote
  4) Contradicted: "128 MB" -> exact Fact #1 quote
  5) Unverified: "guaranteed" (yellow — insufficient evidence, not called false)
- Scene 4 (1140-1530): Assets & Direction — 3 cards: brand.yaml | eval_cases.jsonl | review_report.md.
  Subtext: "Export & own reusable evaluation assets. Automated continuous model improvement is planned — not built yet."
- Scene 5 (1530-1800): CTA — VoiceQA logo mark, "Check every docs PR before merge.", "Free 3-doc public audit · MIT Open Source · Local-First".

### 15s Social Cut (VoiceQA15s, 450 frames)
- 0-120: Draft flashes "128 MB" / "HIPAA certification" / "zero downtime".
- 120-330: VoiceQA BLOCKED (2.25) snaps in with exact quotes (64 MB, Fact #3, Policy Violation).
- 330-450: "VoiceQA · MIT Open Source · Free 3-doc public audit."

### Audio
- If public/voiceover.wav exists, mix & normalize to -16 LUFS via ffmpeg loudnorm.
- Otherwise render crisp subtle Web-Audio ambient bed + soft tick SFX so video works cleanly both muted and unmuted.

### Forbidden Claims
- NEVER claim fine-tuning beats prompting.
- NEVER claim paying customers, measured time savings, or production-grade cloud security.
- NEVER pretend automated factual rewriting or live retraining is already implemented.

### QA Before Finishing
- Export 1 PNG frame per scene for 16:9 and 9:16 and check clipping, font legibility, and mobile safe zones.
- Verify output dimensions, FPS, duration, and codecs with ffprobe.
```
