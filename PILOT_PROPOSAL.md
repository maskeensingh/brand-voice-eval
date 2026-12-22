# Two-Week Paid Pilot Proposal (Hypothesis — Not Yet Sold)

> **Pricing hypothesis:** `$2,000–$4,000` fixed fee for 2 weeks. Present as a **proposed experiment** to test willingness to pay, not as established market pricing.

---

## Objective
Run VoiceQA alongside `{Customer}`'s real documentation, changelog, or release-note workflow for 2 weeks to measure whether it **saves reviewer time**, **catches factual/brand-voice errors pre-merge**, and **avoids noisy false positives** better than manual review + existing prompts alone.

## Week-by-Week Deliverables

### Week 1 — Brand Setup & Baseline
- **Day 1–2:** Kickoff (45 min) to agree on voice tenets, prohibited terms, compliance-sensitive claims, and 15–30 approved reference docs/release notes.
- **Day 3:** Build versioned `brand.yaml`, `rubric.yaml`, and `style_guide.md` + run leakage/provenance check on golden test set (20–30 customer-approved cases).
- **Day 4–5:** Run baseline audit on recent drafts/changelogs (comparing customer's current drafting workflow vs. VoiceQA checks) and deliver **Week 1 Findings Memo**.

### Week 2 — Live Review Workflow & Measurement
- **Day 6–8:** Run VoiceQA locally or inside `{Customer}`'s private GitHub Actions runner on real incoming PRs/drafts (blocking **only** on high-confidence deterministic rules; warning-only on subjective/unverified items).
- **Day 9:** Blinded 2-reviewer check on 10–15 sample items to measure real inter-rater and judge agreement (no claimed calibration until measured).
- **Day 10:** Final **Before-vs-After Pilot Report** (using measured data only), recommended next step (adopt / adjust / walk away), and full ownership handoff of brand config + golden set.

## What the Customer Provides
- 15–30 approved, non-confidential/licensed docs or changelogs (no secrets or PII).
- 1–2 reviewers for ~45 minutes total (kickoff + blind rating + wrap-up).
- Pre-pilot estimate or timestamp log of average review time per doc.

## Proposed Success Criteria (Go / No-Go After Day 10)
| Criterion | Target |
|---|---|
| Recall on customer-defined prohibited terms & known spec conflicts | `>= 90%` |
| False-positive rate on **blocking** PR checks | `<= 5%` |
| Editor usefulness rating (`%` of warnings worth acting on) | `>= 70%` |
| Review-time impact vs. baseline | Measurable reduction (honestly reported even if `0%`) |
| Recommendation discipline | Explicitly recommend **not** fine-tuning if prompting + linter already meets the bar |

## Explicitly Out of Scope
- Public multi-tenant SaaS hosting (until auth & security checklist in `SECURITY_AUDIT.md` is complete).
- Legal or regulatory compliance certification.
- Guaranteed traffic, SEO, or revenue uplift.
- Unconsented training on customer content.
