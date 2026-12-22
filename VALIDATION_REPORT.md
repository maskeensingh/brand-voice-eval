# Independent Validation Report — Unseen Realistic Multi-Section Docs

**Date:** 2026-12-22
**Engine tested:** Unmodified Phase Four `voiceqa` (`northstar-api` brand config)
**Input set:** [`eval/validation_unseen/`](eval/validation_unseen/) — 4 brand-new multi-section Markdown documents (9 total sections, code fences, Markdown tables, changelogs, release notes, launch announcements).
**Zero tuning performed against these documents.**

> **Important limitation:** These documents are original synthetic customer-style drafts, not real production pull requests from paying customers. Do **not** cite these figures as proven production accuracy.

---

## Summary Table

| Document | Sections | Runtime | Planted Issues | Caught | Missed / Caveats | Noise / UX Friction |
|---|---:|---:|---|---|---|---|
| `01_api_docs_webhooks.md` | 3 | `8.2 ms` | 1 timeout contradiction (`10s` vs `5s`), 2 table delays (`30s`, `2m`) absent from facts, 1 negated caveat | **4/4 caught** (contradiction blocked; table values warned; negation NOT falsely accused) | None | `missing_tradeoff` fired on 2 factual API reference sections |
| `02_changelog_q4.md` | 2 | `5.5 ms` | 4 prohibited terms, `!`, promo opener, unverified `55%` speed claim | **7/7 caught** (4 blocking errors + unverified `55%` + hype warnings) | None | Duplicate warnings (`improving... by 55%` + `55%`, `zero downsides` both prohibited + unverifiable) |
| `03_release_notes_v3.md` | 3 | `5.8 ms` | 2 unverified compliance claims (`SOC 2 certified`, `HIPAA compliant`) | **2/2 caught** (non-blocking warnings; clean sections passed) | None | Full-sentence `content_claim` duplicated the 2 compliance flags |
| `04_product_announcement.md` | 1 | `5.2 ms` | `seamless`, feature contradiction (`automatic multi-region failover`), `zero downtime`, `!` | **3/4 caught separately** (`seamless`, feature contradiction, `!`) | `zero downtime` suppressed by sentence-level dedup with `feature_contradiction` | `missing_tradeoff` fired despite residency caveat in para 2 |

---

## Aggregate Measurements (9 Sections, 4 Unseen Documents)

- **Planted blocking issues (contradictions + prohibited terms):** `7/7` detected (`recall = 1.00`, `0` false blocking errors).
- **Planted unverified claims (metrics + compliance):** `5/5` detected (`recall = 1.00`).
- **Negation handling:** `"does not support automatic replay"` (`01_api_docs_webhooks.md`) passed with `0` false contradictions.
- **Evidence citation correctness:** Every factual contradiction cited the exact conflicting rule/number (`10 seconds` vs `5 seconds`; `automatic multi-region failover` vs source fact).
- **Runtime:** **`5.2–8.2 ms` per multi-section document** (deterministic engine, zero API latency, zero cost).
- **Reviewer inspection estimate (unmeasured — estimate to verify in pilot):** ~1–2 min to scan flagged annotations per doc vs ~5–10 min manual line-by-line audit (must be **measured**, not claimed, during a real pilot).

## Concrete Quality Issues Observed (Do Not Hide)

1. **Duplicate warnings create editor friction:** Single bad claims sometimes emit 2–3 warnings (`55%` + `improving CLI startup speed by 55%`; sentence-level `content_claim` duplicating `SOC 2` + `HIPAA`).
2. **`missing_tradeoff` over-fires on reference/changelog sections** that legitimately just document headers or breaking changes.
3. **Sentence-level substring dedup can hide a second issue** (`zero downtime`) inside a sentence already flagged as a `feature_contradiction`.
4. **Still untested in the wild:** Real customer PR diffs, MDX/JSX components, multi-file cross-doc contradictions, and blinded human satisfaction ratings.
