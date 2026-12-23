# Storyboard, Brand Colors & Animation Specifications

## Brand Design Tokens (Matches Real VoiceQA Dashboard)
| Token | Hex | Usage |
|---|---|---|
| `bg` | `#0F1419` | Full canvas background |
| `surface` | `#171E26` | Primary cards / window frame |
| `surfaceAlt` | `#1F2933` | Nested chips / code quotes |
| `border` | `#2C3846` | 1px subtle dividers |
| `text` | `#E6EDF3` | Primary headings & body |
| `muted` | `#93A4B5` | Labels, synthetic disclaimers |
| `accent` | `#38BDF8` | VoiceQA dot, focus highlights |
| `pass` | `#22C55E` | Supported / verified check badge |
| `warn` | `#F59E0B` | Unverified (insufficient evidence) |
| `fail` | `#EF4444` | Contradicted / Policy Violation |

## Typography
- **Headings / UI:** `Inter` (`700` display 64–76px landscape / 54–62px vertical; `500` body 24–28px)
- **Code / Quotes / Badges:** `JetBrains Mono` (`500` 18–22px)

## Motion & Timing Specs (30 FPS)
- **Entry spring:** `spring({ frame, fps: 30, config: { damping: 18, stiffness: 120, mass: 0.9 } })`
- **Fade+Slide:** opacity `0 → 1` over `12` frames, `translateY(16px → 0px)`
- **Transitions:** `10`-frame subtle cross-fade (no zoom-spin transitions!)
- **Safe Margins:** `96px` horizontal / `72px` vertical (`16:9`); `72px` horizontal / `140px` top-bottom (`9:16` to clear LinkedIn/Reels UI overlays)

## Scene-by-Scene Breakdown (60s = 1,800 Frames)
| Scene | Time | Frames | Visual | Exact On-Screen Headline | Motion |
|---|---|---|---|---|---|
| 1 — Problem | `0–7s` | `0–210` | AI draft typing out with glowing red/amber underlines on `128 MB`, `zero downtime`, `HIPAA certification` | *"AI-generated technical docs can ship repeated factual mistakes."* | Typewriter + pulse highlight |
| 2 — Real UI | `7–19s` | `210–570` | Real `voiceqa_dashboard_home.png` inside dark browser frame + label `Local MVP v0.1 · Synthetic Demo` | *"VoiceQA checks drafts against approved company knowledge."* | Slow Ken Burns `1.00 → 1.04` |
| 3 — Evidence | `19–38s` | `570–1140` | Stacked Northstar result cards (`OVERALL 2.25 BLOCKED`): Policy Violation, HIPAA Contradicted (Fact #3), `128 MB` Contradicted (Fact #1), `guaranteed` Unverified | *"Contradictions quote exact sources. Unverified ≠ false."* | Staggered card reveal (`18` fr gap) |
| 4 — Assets | `38–51s` | `1140–1530` | 3 artifact tiles (`brand.yaml`, `eval_cases.jsonl`, `review_report.md`) + dashed future arrow labeled `Planned` | *"Keep reusable eval assets. Continuous improvement is our roadmap."* | Horizontal tile flow |
| 5 — CTA | `51–60s` | `1530–1800` | VoiceQA dot logo + `53/53 synthetic tests · 0.42 ms mean` + CTA pill | *"Free 3-doc public audit · MIT Open Source · Local-First"* | Calm scale settle |

## 15-Second Cut (450 Frames)
- `0–4s (0–120)`: Draft flashes 3 risky claims.
- `4–11s (120–330)`: VoiceQA `BLOCKED 2.25` + exact citations (`64 MB`, Fact #3, Policy Violation no citation).
- `11–15s (330–450)`: *"VoiceQA · Free 3-doc public audit · MIT Open Source."*
