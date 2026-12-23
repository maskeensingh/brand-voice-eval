# 12 — Customer Demonstration Playbook (Zero Deception, Real Local App)

**Start command:** `.venv/bin/python -m voiceqa.cli serve` → open **`http://127.0.0.1:8000`**.

---

## 7-Scene Core Storyline (5-Minute Sales Demo)

| Time | Scene | Exact Screen | What You Say (Verbatim) |
|---|---|---|---|
| **0:00–0:40** | **1. Current Problem** | `Linter` tab (sample draft loaded) | *"Here's a classic AI-drafted release note: reads smoothly, sneaks in 'seamlessly unlocks', invents '60% faster' and 'HIPAA certified', and quietly changes a 64 MB buffer to 128 MB."* |
| **0:40–1:30** | **2. Evaluation** | Click **Evaluate Draft** | *"In under 10 milliseconds, VoiceQA blocks the banned marketing words, quotes the exact line contradicting `128 MB` (`"defaults to a 64 MB..."`), and conservatively marks `60%` and `HIPAA certified` as **Unverified** — never falsely accusing a writer of lying."* |
| **1:30–2:20** | **3. Fair Improvement** | Scroll to **Before vs. After** | *"Here's our local deterministic cleaner stripping hype openers and punctuation. I'll be totally upfront: it's rule-based locally — plug in Claude/GPT or a custom model if you want full rewriting."* |
| **2:20–3:05** | **4. Measured Evidence** | `Benchmarks` tab | *"Here's our honest ML benchmark: strong prompting tied a tiny 28-pair LoRA on quality (`4.66` vs `4.66`) because the LoRA copied input bullets (`0.765`). That's why we never force fine-tuning. Below are our 36- and 24-case synthetic stress tests — great regression gates, not production proof yet."* |
| **3:05–3:50** | **5. Feedback Loop** | `Blind Review` tab | *"Every flagged or edited item can be rated blind (`A/B/C`) by two humans to calibrate rules and judges — zero fake calibration scores shown until `n >= 10` and `QWK >= 0.70`."* |
| **3:50–4:30** | **6. Ownership** | Click **Export `.md`** + `Brand Config` | *"You own `brand.yaml`, `rubric.yaml`, your golden test set, and every exported `.md`/`.json` audit report — no lock-in to our UI or a single AI vendor."* |
| **4:30–5:00** | **7. Low-Risk CTA** | Back to summary | *"Want to run this on 3 of your public changelogs for free — or a 2-week `$249` founding pilot inside your own GitHub repo?"* |

## Variant Cuts
- **60-second demo (cold video / booth):** Scene 1 (`10s`) → Scene 2 (`25s`, highlight `128 MB` vs `64 MB` quote + `Unverified`) → Scene 6 (`15s`, Export `.md`) → CTA (`10s`).
- **3-minute demo (warm inbound):** Scenes 1, 2, 4 (honest LoRA tie), 6, 7.
- **Technical deep dive (CTO / Staff Eng, 15 min):** Add CLI `voiceqa lint --format github`, `voiceqa check-leakage finetune/examples.json` (catching `174/189` leaked copies), `SECURITY_AUDIT.md`, and `train_lora_v2.py` val-only checkpoint selection.
- **Personalized demo template:** Replace `Meridian Cloud` draft with **1 public customer changelog** + **2–3 bullet specs copied from their own release notes**. Save locally under a temp brand profile (delete after call if requested).

## Backup Demo & Failure Recovery Plan
- **Backup:** Pre-record a clean 1080p screen recording of the 5-min flow AND export one `meridian-cloud-review.md` file beforehand.
- **If localhost fails to bind:** Port `8000` busy → run `.venv/bin/python -m voiceqa.cli serve --port 8001` or fall back directly to CLI (`voiceqa lint ...`) + pre-exported `.md` report.
- **Never fake live retraining:** State clearly that live one-click retraining is *Stage B/C planned*, not live in the dashboard today.
