# 18 — Explainer Video Storyboard & Audio Spec (60s / 30s / 15s / Silent)

## Verified Free Programmatic Video Stack (No Paid Video APIs!)
- **Remotion** (React + TypeScript): **FREE for individuals & companies with ≤ 3 total people** (founders + contractors + employees). Paid seat ($25/mo) only once headcount ≥ 4 (`remotion.dev/license`).
- **FFmpeg** (LGPL/GPL): Free for any company size (final H.264/MP4 encoding + loudness normalization).
- **Voiceover (Free Local Options):**
  - **Option A (Best quality, zero license headache):** Record your own voice on phone/laptop mic (`-16 LUFS`, high-pass filter 80 Hz in FFmpeg).
  - **Option B (Local TTS):** **Piper TTS** (**MIT License**, free commercial use) or **Kokoro TTS** (open-weight permissive — verify exact model card before commercial distribution).

---

## 60-Second Master Storyboard (`1920×1080` + `1080×1920`, 30 FPS = 1,800 frames)

| Time (Frames) | Scene | Visual / Motion Spec | On-Screen Text | Voiceover (Natural, 145 WPM) |
|---|---|---|---|---|
| **0–6s (0–180)** | **1. Hook** | Dark slate `#0F1419` canvas; subtle glowing prompt box dissolves into drifting red tokens | *"How much of your AI actually belongs to you?"* | "Your team uses AI every day. But how much of that intelligence actually belongs to you?" |
| **6–16s (180–480)** | **2. Pain** | Split animation: Draft says `"seamlessly unlocks 128 MB"` / `"60% faster"` / `"HIPAA certified"`; calendar ticks repeated manual edits | *"AI hype. Wrong numbers. Lost edits."* | "Every week, drafts sneak in buzzwords, invent benchmarks, or quietly change a 64-megabyte limit to 128. Senior engineers fix the same mistakes—and those fixes vanish." |
| **16–28s (480–840)** | **3. Capture** | Animated flow diagram: `Specs` + `brand.yaml` + `Human Edits` lock into versioned `Golden Eval Set` cards | *"Turn specs & edits into owned rules."* | "VoiceQA captures your approved specs, brand rules, and human edits as structured checks and versioned evaluations—right inside GitHub." |
| **28–42s (840–1260)** | **4. Live Check** | Clean recreated UI card of actual **Meridian Cloud** result (`BLOCKED`, `128 MB` → `Contradicted` w/ source quote `"64 MB"`, `60%` → `Unverified`, `5–8 ms`) | *"Verified: 128 MB ≠ 64 MB"* | "Before a PR merges, deterministic checks block banned hype, quote the exact conflicting spec, and mark unsupported claims as unverified—in under ten milliseconds." |
| **42–52s (1260–1560)** | **5. Own It** | Three crisp artifact badges slide out: `brand.yaml` · `eval.jsonl` · `audit.md` + note *"Works with Claude, GPT, or local models"* | *"Portable rules. Zero lock-in."* | "You own every config, eval set, and report—portable across Claude, GPT, or local open-weight models. Fine-tune only when fair evals prove it wins." |
| **52–60s (1560–1800)** | **6. CTA** | High-contrast clean card (`VoiceQA` logo dot `#38BDF8`, open-source MIT note, CTA) | *"Request a free 3-doc audit."* | "Stop fixing the same AI mistakes twice. Request a free three-doc audit—or run VoiceQA open source today." |

---

## Variant Cuts
- **30-second Social Cut (LinkedIn/X):** `0–4s` Hook → `4–10s` `128 MB` bug → `10–21s` Quote + Unverified + `~6 ms` → `21–26s` Exportable YAML/Eval ownership → `26–30s` CTA.
- **15-second Ad Cut (Future Paid Test):** `0–3s` `"AI changed 64 MB to 128 MB."` → `3–10s` Exact quote contradiction check in PR → `10–15s` `"Try free on 3 docs — VoiceQA."`
- **Silent Autoplay Website Loop (20s):** Bold kinetic captions only (no VO dependency!), `128 MB ≠ 64 MB` highlight → `brand.yaml` + `audit.md` badges → smooth crossfade loop.

## Caption File (`captions_60s.srt`)
```srt
1
00:00:00,000 --> 00:00:05,800
Your team uses AI every day.
How much of that intelligence belongs to you?

2
00:00:06,000 --> 00:00:15,600
Drafts sneak in buzzwords, invent benchmarks,
or change a 64 MB limit to 128 MB.

3
00:00:16,000 --> 00:00:27,600
VoiceQA turns specs, brand rules, and human edits
into versioned checks right inside GitHub.

4
00:00:28,000 --> 00:00:41,600
Deterministic checks block hype, quote conflicting specs,
and mark unsupported claims as unverified—in <10 ms.

5
00:00:42,000 --> 00:00:51,600
You own every config, eval set, and audit report.
Portable across Claude, GPT, or local open-weight models.

6
00:00:52,000 --> 00:01:00,000
Stop fixing the same AI mistakes twice.
Request a free 3-doc audit or run VoiceQA open source.
```

## Sound Design & Assets
- **Music:** Minimal ambient pulse (`-24 dB` under VO) — use CC0 / YouTube Audio Library / synthetic Web Audio pad (zero copyrighted tracks!).
- **SFX:** Crisp soft key-tick on each violation highlight (`-18 dB`), subtle whoosh on transitions.
- **Visual honesty rule:** Label Meridian Cloud clearly as a **synthetic demo brand** (`"Meridian Cloud (demo)"`). **Zero fabricated customer logos or fake revenue charts.**
