# Pilot Playbook — VoiceQA Customer-Ready Onboarding & Evaluation

> **Epistemic notice:** Zero paying customers, zero completed external pilots, zero measured customer time savings, and zero testimonials exist yet. All templates below contain **empty fields** to be populated only with verified customer measurements.

---

## 1. Reusable Customer Onboarding Flow (Local Pilot)

1. **Create brand profile** (Dashboard → **Brand Config** → *Create Brand Profile*, or `POST /api/brands`):
   - Brand slug, display name, audience, tone summary.
   - Approved technical terms + prohibited hype/marketing terms.
2. **Upload approved reference material** (Dashboard → **Brand Config** → *Upload Reference Doc*, or `POST /api/brands/{slug}/references`):
   - Release specs, changelog facts, API reference notes, style guidelines (`.md`/`.txt`, ≤512 KB each).
3. **Evaluate candidate drafts** (Dashboard → **Linter** → paste draft or upload `.md` + enter supporting facts).
4. **Review evidence-grounded findings:**
   - Every factual flag includes **original claim**, **supporting source quote**, **status** (`Supported` / `Contradicted` / `Unverified — insufficient evidence`), **confidence**, and **recommended next action**.
5. **Compare Before vs. After** and **Export Review Report** (`.md` or `.json`, containing SHA256 draft metadata, verdict, scores, evidence table, and limitations).
6. **Optional CI gate:** Copy [`.github/workflows/voice-qa.yml`](.github/workflows/voice-qa.yml) into the customer's docs repo (blocks only on high-confidence deterministic errors).

---

## 2. Five-Minute Live Demo Script

1. **Minute 0–1 (Setup):** Switch between **Meridian Cloud** (observability) and **Northstar API Gateway** (webhooks) in the top-right dropdown. Show approved vs. prohibited terms.
2. **Minute 1–2 (Catch Hype + Fact Errors):** Load the sample draft on **Linter** → click **Evaluate Draft**. Highlight:
   - `BLOCKED` verdict on prohibited terms.
   - Exact source citations distinguishing **`Contradicted`** (`zero downsides`) from **`Unverified`** (`60%`, `HIPAA certified`).
3. **Minute 2–3 (Live Numerical & Feature Contradiction):** Paste a draft claiming `"128 MB ring buffer"` against fact `"64 MB ring buffer"` — show automatic contradiction detection with exact quote `#1` (no manual forbidden list required!).
4. **Minute 3–4 (Export + PR Gate):** Click **Export .md Report**, then run `voiceqa lint --format github` showing non-blocking warnings on subjective/unverified items vs blocking errors on clear violations.
5. **Minute 4–5 (Honesty & Calibration):** Show **Benchmarks** (including both the honest LoRA tie + copying discovery and the 36-case + 24-case stress test tables) and **Blind Review** (zero fabricated calibration claims).

---

## 3. Pilot Scope, Pricing Assumptions & Go/No-Go Criteria (Hypotheses)

- **Proposed duration:** 2 weeks (fixed scope).
- **Pricing hypothesis:** `$2,000–$4,000` one-time pilot (to be tested; not validated revenue).
- **Customer provides:** 15–30 approved docs/changelogs, 1–2 reviewers for blind scoring (45 min total), and explicit sign-off that reference docs contain no secrets/PII.
- **Included deliverables:** Brand profile bundle, CI PR workflow, baseline-vs-assisted evaluation report, and blind human-calibration summary.
- **Success criteria (decide go/no-go after week 2):**
  - `>= 90%` recall on customer-defined prohibited terms and known spec contradictions.
  - `<= 5%` false-positive rate on **blocking** PR errors.
  - Reviewers agree `>= 70%` of flagged warnings are worth fixing.
  - Measurable reduction in manual editing minutes per doc compared with pre-pilot baseline.

---

## 4. Customer Feedback Form Template (Fill During Pilot)

| Question | Response (Leave Blank Until Collected) |
|---|---|
| Reviewer role / team | |
| How many drafts were reviewed? | |
| Which 2 findings were **most valuable**? | |
| Which 2 findings were **false positives / annoying**? | |
| Did any contradiction or unverified claim slip past? | |
| Would you turn on blocking CI checks for prohibited terms? (Yes / No / Why) | |
| Would you keep paying after the pilot? At what monthly price? | |
| What is missing before adopting weekly? | |

---

## 5. Before-vs-After Pilot Report Template (Populate Only With Measured Data)

| Metric | Before VoiceQA (Baseline) | After VoiceQA (Pilot) | Delta | Measurement Method |
|---|---:|---:|---:|---|
| Docs/changelogs reviewed | `TBD` | `TBD` | `TBD` | Logged count |
| Avg manual review time / doc (min) | `TBD` | `TBD` | `TBD` | Self-timed or PR timestamps |
| Prohibited marketing terms merged | `TBD` | `TBD` | `TBD` | Audit of sample PRs |
| Factual/spec errors caught pre-merge | `TBD` | `TBD` | `TBD` | Confirmed by tech owner |
| False-positive blocking alerts | `N/A` | `TBD` | `TBD` | Dismissed PR annotations |
| Reviewer agreement (`QWK`) | `N/A` | `TBD` | `TBD` | Blind Review tab (`n >= 10`) |

---

## 6. Security & Deployment Boundary

- **Current mode:** **Local-only MVP** (`127.0.0.1`), `auth_enabled: false`.
- **Implemented protections:** Filename sanitization, path-traversal prevention, 512 KB upload cap, extension allowlist (`.md/.markdown/.txt`), prompt-injection detection + XML delimiter fencing, `tenant_id` scoping on storage queries, zero draft-content logging, and strict CSP/security headers.
- **Required before public multi-customer hosting:** Authentication (OIDC/SSO or API keys), server-derived tenant identity (never client-supplied `tenant_id`), TLS termination, rate limiting, encrypted backups, and security penetration testing.
