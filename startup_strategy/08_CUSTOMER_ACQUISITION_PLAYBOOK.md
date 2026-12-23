# 08 — Founder-Led Customer Acquisition Funnel

## End-to-End Funnel Architecture

| Stage | Exact Action | Required Material | Customer Expectation | Target Metric (Hypothesis) | Time / Deal | Common Failure Reason | Next Action |
|---|---|---|---|---|---:|---|---|
| **1. Discovery** | Verify 1 real human buyer in target role | `06_VERIFIED_PROSPECTS.csv` | None | 50–100 verified | 3 min | Pitching former employees | Log source URL + date |
| **2. Qualification** | Confirm GitHub/docs cadence ≥2–3/wk | Public changelog/docs | None | 60%+ fit | 2 min | Low publishing volume | Drop to Tier C |
| **3. Outreach** | Send short personalized note (NO `$4K` pitch!) | `10_OUTREACH_MESSAGES.md` | 10-sec read | 10–25% reply | 4 min | Generic AI-sounding spam | Follow up Day 3 & Day 8 |
| **4. Free Diagnostic** | Audit 3 public docs/changelogs privately | `voiceqa cli` + `.md` export | Zero commitment | 30–50% reply→call | 15 min | False-positive noise | Trim rules before sharing |
| **5. Discovery Call** | Run 20-min call (listen 70%, demo 25%) | `11_CUSTOMER_DISCOVERY_SCRIPT.md` | Honest learning | 40% show→qualified | 20 min | Pitching too early | Quantify hours & risk |
| **6. Custom Demo** | 5-min demo on *their* public doc sample | `12_DEMO_PLAYBOOK.md` | Proof it works | 50%→pilot offer | 15 min | Overpromising LLM magic | Show limits candidly |
| **7. Paid Pilot** | Offer `$249` Founding 2-Week Pilot | `PILOT_PROPOSAL.md` | Low risk, clear ROI | 25–40% offer→paid | 2–3 hrs | Too expensive / slow legal | Run locally or private CI |
| **8. Subscription** | Convert to `$149–$299/mo` ongoing PR gate | Measured Day-10 report | Ongoing value | 50–70% pilot→sub | 30 min | Tool stops being used | Tie to weekly PR checks |
| **9. Referral** | Ask happy pilot for 2 peer intros | Case study (w/ permission) | Easy warm intro | 1 intro per 2 happy | 10 min | Asking before value proven | Track in `25_OUTREACH_TRACKER.csv` |

## Three 30-Day Funnel Scenarios (Hypotheses — NOT Guaranteed Outcomes)

| Metric | Conservative | Moderate | Optimistic |
|---|---:|---:|---:|
| Personalized outreach sent | `50` | `80` | `100` |
| Replies (`%`) | `5` (10%) | `12` (15%) | `22` (22%) |
| Discovery calls completed | `3` | `7` | `12` |
| Custom demos delivered | `2` | `5` | `8` |
| Paid founding pilots (`$249`) | **`0–1`** | **`2`** | **`4`** |
| Recurring conversions (`$149/mo`) | `0` | **`1`** | **`2–3`** |
| Month-1 cash collected | `$0–$249` | **`$498–$647`** | **`$996–$1,443`** |

- **Daily outreach capacity (solo founder without losing personalization):** **`5` deeply researched messages/day** (`~45 min/day`: 15 min verify + 20 min personalize + 10 min log/follow-up) = `25/week` = `100/month`. Never blast 50 generic notes/day!
- **Tracking:** Maintain every metric inside [`25_OUTREACH_TRACKER.csv`](25_OUTREACH_TRACKER.csv) (`status`, `reply`, `meeting_date`, `objections`, `pain_pattern`, `next_action`, `revenue_usd`).
