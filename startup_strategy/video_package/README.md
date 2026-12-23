# VoiceQA — Self-Contained Video Production Package

**Status:** Ready to render locally via **Claude Code + Remotion + TypeScript + FFmpeg** (`$0` cost, no paid video/TTS APIs).
**Verified Date:** 2026-12-23 · **Team ≤ 3:** eligible for Remotion free license tier.

## Contents
- `screenshots/voiceqa_dashboard_home.png` (`1440×960`, real local VoiceQA Linter screenshot)
- `screenshots/founder_dashboard.png` (`1440×1200`, real offline Founder Operating Dashboard screenshot)
- `01_CLAUDE_CODE_PROMPT.md` — Final standalone Claude Code prompt (60s 16:9, 60s 9:16 vertical, 15s social)
- `02_STORYBOARD_AND_SPECS.md` — Scene-by-scene storyboard, brand colors, typography, and spring animation specs
- `03_VOICEOVER_SCRIPT.md` — Exact VO scripts for 60s explainer & 15s social cut
- `04_CAPTIONS_60s.srt` — Timed captions ready to burn in or upload to LinkedIn / YouTube / X

## Exact Rendering Commands (Run on Your Mac)
```bash
# 1. Install free FFmpeg (not currently installed on this Mac)
brew install ffmpeg

# 2. Copy package into an isolated folder outside Git
mkdir -p ~/voiceqa-video/public/screenshots
cp ~/brand-voice-eval/startup_strategy/video_package/screenshots/*.png ~/voiceqa-video/public/screenshots/
cp ~/brand-voice-eval/startup_strategy/video_package/04_CAPTIONS_60s.srt ~/voiceqa-video/public/

# 3. Bootstrap Remotion & open Claude Code
cd ~/voiceqa-video
npx create-video@latest --blank .
npm install @remotion/google-fonts @remotion/cli lucide-react
claude
# Paste the prompt from 01_CLAUDE_CODE_PROMPT.md into Claude Code!

# 4. After Claude Code builds the compositions, render all 3 outputs:
npx remotion render src/index.ts VoiceQA60s out/voiceqa_60s_16x9.mp4
npx remotion render src/index.ts VoiceQA60sVertical out/voiceqa_60s_9x16.mp4
npx remotion render src/index.ts VoiceQA15s out/voiceqa_15s_16x9.mp4

# 5. Quick QA check
ffprobe -v error -show_entries stream=width,height,r_frame_rate,duration -of default=noprint_wrappers=1 out/voiceqa_60s_16x9.mp4
```

## Strict Honesty Rules
- **Verified capabilities ONLY:** deterministic contradiction/policy detection, exact source quoting, `.md`/`.json` audit export, local-first CLI/API/dashboard (`53/53` automated tests, `0/7` false-supported & `18/18` citations on synthetic `heldout_factuality_v3`, `0.42 ms` mean latency).
- **Do NOT claim:** fine-tuning beats prompting, customer adoption, measured customer time savings, automated factual rewriting, live continuous retraining, or production-grade cloud security.
