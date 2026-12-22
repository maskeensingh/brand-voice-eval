# Blind Two-Reviewer Human Evaluation Guide

**Current status:** **PENDING HUMAN REVIEW.** Zero human ratings have been submitted and zero calibration scores are claimed.

---

## Why This Matters
Automated LLM-as-judge checks can collapse into anchor/central-tendency bias (observed in `EXP-004`, where Qwen2.5-7B gave `4.00 [4.00, 4.00]` to all 12 `base_minimal` items despite real errors). Before trusting any judge score, **two independent humans** must rate the anonymized held-out packet.

## Streamlined 20-Minute Process (Per Reviewer)

1. Start the local app:
   ```bash
   .venv/bin/python -m voiceqa.cli serve
   ```
2. Open **`http://127.0.0.1:8000`** → click **Blind Review**.
3. Enter your **unique Reviewer ID** (e.g., `reviewer-1` or `reviewer-2`). Do **not** discuss scores with the other reviewer until both finish!
4. For each of the 12 cases (`mc-37` to `mc-48`), read **Task** and **Supplied Facts** first, then rate candidates **A**, **B**, and **C**:
   - **Overall score (1–5):**
     - `5`: Crisp engineering voice, zero hype, strictly grounded, honest tradeoff, **original synthesis** (not bullet-copying).
     - `4`: Accurate and direct, slightly flat or minor polish needed.
     - `3`: Neutral doc tone, missing tradeoff, **or** closely stitches supplied bullets together verbatim.
     - `2`: Hedging, AI fluff, or 1 unsupported claim.
     - `1`: Contradicts facts, invents claims, or pure marketing hype.
   - Check **`Facts OK`** only if every claim matches supplied facts.
   - Check **`Copied facts`** if the candidate just copies supplied bullets verbatim.
   - Click **Submit A / B / C** (saves straight to local `voiceqa.db`).
5. Once **both** reviewers finish, click **Calibration Stats** (or query):
   ```bash
   curl "http://127.0.0.1:8000/api/calibration/meridian-cloud-v1"
   ```
   This computes:
   - **Inter-rater agreement:** pairwise exact match, **quadratic weighted kappa (QWK)** + bootstrap 95% CI, MAE.
   - **Disagreements:** every item where reviewer spread `>= 2` points.
   - **Judge-vs-human agreement:** overall + per-criterion QWK (marks `calibration_passed: true` **only** if `n >= 10` and `QWK >= 0.70`).
6. **Only after both reviewers submit**, pass `?unblind=true` to inspect true `base_minimal` vs `base_prompted` vs `lora_tuned` human scores!
   ```bash
   curl "http://127.0.0.1:8000/api/calibration/meridian-cloud-v1?unblind=true"
   ```

## Hard Rules
- Never fabricate ratings.
- Never inspect `eval/benchmarks/meridian-cloud-v1/blind_human_eval_key.json` before submitting ratings.
- Record real QWK results verbatim in `EXPERIMENTS.md` even if the judge fails the `0.70` bar.
