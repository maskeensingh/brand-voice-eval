# Independent Customer Evaluation Protocol (Blinded)

> **Purpose:** Separate **developer-authored synthetic fixtures** (`eval/stress_test/*.jsonl`, `eval/validation_unseen/`) from **real independent evidence**. Do **not** claim real-world accuracy until this protocol is executed on customer-provided or properly licensed material.

---

## 1. Corpus & Independence Rules
- **Source:** 20–40 real Markdown documents (docs, changelogs, release notes, blog drafts) provided by a consenting pilot customer (or publicly licensed CC-BY/MIT docs — **never** unlabeled scraped third-party sites).
- **Pairing:** Each document is paired with its **real release spec / engineering ticket / PR description** written *before* the draft existed.
- **No tuning peek:** The VoiceQA engine and brand YAML are **frozen** (SHA256 recorded) before the independent evaluation set is labeled and scored.

## 2. Independent Ground-Truth Labeling (Before Running VoiceQA)
Two independent reviewers (not the engineer who wrote VoiceQA rules!) label each document **before** viewing tool output:
1. `has_prohibited_term` (yes/no + exact quote)
2. `has_factual_contradiction` (yes/no + exact conflicting draft phrase + spec quote)
3. `has_unverified_claim` (yes/no + claim absent from spec)
4. `brand_voice_acceptable` (1–5 scale, independently)
5. `baseline_manual_review_seconds` (wall-clock time to review without VoiceQA)

## 3. Blind Execution & Measurement
1. Run frozen `voiceqa` against the corpus; store outputs with SHA256 hashes.
2. Compute **exact** precision, recall, F1, FPR, and FNR separately for:
   - Blocking checks (`prohibited_term`, `factual_contradiction`, `prompt_injection`)
   - Advisory checks (`unverifiable_claim`, `hedge_phrase`, `promo_cta`)
3. Present anonymized findings to editors to score **usefulness (1 = noisy/wrong, 2 = minor, 3 = worth fixing)**.
4. Record **disagreements**, **missed real errors**, and **false accusations** verbatim.

## 4. Reporting Rule
Every report must label its evidence tier explicitly:
- **Tier 1 (Internal Synthetic):** Developer-authored stress tests (useful for regression testing, **not** customer accuracy claims).
- **Tier 2 (Public Unseen Sample):** Unmodified runs on fresh docs created after code freeze.
- **Tier 3 (Independent Customer Pilot):** Licensed real docs labeled independently prior to tool execution — the **only** tier eligible for external accuracy claims.
