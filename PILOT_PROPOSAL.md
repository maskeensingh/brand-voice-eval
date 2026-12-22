# Customer-Facing Two-Week Pilot Proposal & Draft Agreement

> **Important legal notice:** This is a commercial pilot draft for discussion, **not legal advice**. Have qualified counsel review before signing with an external customer.
> **Pricing note:** `$2,000–$4,000` is a **negotiable hypothesis** to validate willingness to pay, not an established price list.

---

## 1. Purpose & Two-Week Scope
Provider (`VoiceQA`) and Customer (`{Customer Name}`) agree to evaluate VoiceQA on Customer's documentation, changelog, or release-note workflow for **10 business days** (`{Start Date}` – `{End Date}`), running locally or inside Customer's own private GitHub Actions environment.

## 2. Deliverables
1. **Brand Profile Bundle:** Versioned `brand.yaml`, `rubric.yaml`, and approved/prohibited terminology rules tailored to Customer's style.
2. **Independent Evaluation Set:** 20–30 Customer-approved docs paired with original release specs/PR descriptions, labeled before running VoiceQA.
3. **Draft Review Workflow:** Local CLI / private GitHub Actions PR workflow checking Markdown docs (blocking **only** on high-confidence deterministic rules; warning-only on unverified or subjective flags).
4. **Week 1 Findings Memo** (Day 5) covering initial precision, recall, and false-positive examples.
5. **Final Before-vs-After Pilot Report** (Day 10) with measured review-time impact, error detection, reviewer usefulness, and an honest adopt / adjust / stop recommendation.

## 3. Customer Responsibilities
- Supply 15–30 approved, licensed, non-secret Markdown docs/changelogs (no PII, credentials, or regulated customer data).
- Provide 1–2 reviewers for ~45 minutes total (kickoff, independent blind ratings, Day 10 review).
- Designate a technical owner to confirm factual mismatches vs. false positives.

## 4. Proposed Pricing (Negotiable Hypothesis)
- **Pilot fee hypothesis:** `$2,000–$4,000` fixed fee for 2 weeks, payable upon agreement (or waived/discounted for design partners in exchange for structured feedback — to be agreed mutually).
- **No automatic renewal** into a subscription.

## 5. Success Metrics & Measurement Methods
| Metric | Proposed Target | How Measured |
|---|---|---|
| Recall on Customer prohibited terms & known spec mismatches | `>= 90%` | Independent pre-labeled ground truth (`INDEPENDENT_EVAL_PROTOCOL.md`) |
| False-positive rate on **blocking** PR errors | `<= 5%` | Reviewer-dismissed blocking annotations |
| Warning usefulness | `>= 70%` rated useful | Blinded editor usefulness rating (1–3 scale) |
| Manual review-time delta | Reported honestly (positive, zero, or negative) | Pre-pilot vs. pilot timed reviews |

## 6. Data Handling & Confidentiality
- Pilot runs **locally or inside Customer's own CI runner**; Customer materials are **never** added to public repos, public benchmarks, or unconsented model training runs.
- Each party keeps the other's non-public documents confidential for the pilot duration and deletes local pilot copies within 14 days of completion upon request.
- Do **not** upload sensitive customer data to any hosted instance until security controls in `MIN_SECURITY_PLAN.md` are implemented and verified.

## 7. Exclusions & Limitations
- Does **not** provide legal advice, SOC 2/HIPAA/FedRAMP certification, or guaranteed SEO/traffic/revenue gains.
- Deterministic checks cannot guarantee semantic truth beyond supplied source facts.
- Human review remains required before publishing any customer-facing content.

## 8. Acceptance & Termination
- **Acceptance:** Deliverables are considered delivered once Day 10 report and config files are handed over; Customer owns its custom `brand.yaml` and golden set.
- **Termination:** Either party may stop the pilot at any time with 2 business days' written notice; no further obligation applies beyond completed work agreed in writing.
