# 03 — Problem Research & Verified Evidence

> **Epistemic rule:** Every quantitative claim below separates **external research** (with source URL, date, and limitations), **internal verified experiments**, and **illustrative assumptions**. Zero statistics are fabricated.

---

## 1. Verified External Research Evidence

| # | Theme | Exact Statistic | Source URL & Date | Limitations / Caveats | Supports Our Problem? |
|---:|---|---|---|---|---|
| 1 | **AI adoption baseline** | **71%–89%** of organizations report using AI in at least one business function (varies by survey wording/year). | Secondary aggregations of enterprise AI adoption surveys (e.g. `sdclabs.com`, `kanerika.com`, 2025–2026) | Secondary summaries — verify primary McKinsey/survey PDF before citing in YC deck! | Contextual only |
| 2 | **Manual verification burden** | **87%** of teams regularly re-verify AI agent context; **51%** report substantial staff hours spent reviewing generated outputs. | Secondary summary citing Collibra/enterprise studies (`finesolves.com`, 2025–2026) | Verify exact primary Collibra report sample size before citing externally | **Yes — directly** |
| 3 | **Production error frequency** | **70%** of business leaders report AI apps produce materially incorrect answers/content at least monthly; **14%** report direct financial/revenue impact. | Secondary summary citing Paligo enterprise study (`finesolves.com`, 2025–2026) | Self-reported leader estimates; vendor-sponsored study (Paligo sells CCMS) | **Yes — directly** |
| 4 | **Unmeasured editing cost** | **83%** report checking AI text against primary sources, yet only **27%** formally track/measure the labor time consumed. | Secondary summary (`finesolves.com`, 2025–2026) | Secondary citation; use as hypothesis to test in discovery calls | **Yes — directly** |
| 5 | **RAG baseline hallucination** | Unconstrained enterprise RAG with naive chunking sees **15%–25%** baseline hallucination rates. | `iternal.ai` (2025–2026 industry commentary) | Vendor commentary, not peer-reviewed; varies hugely by domain | **Yes — grounding gap** |
| 6 | **Default model hallucination** | Default consumer/enterprise endpoints show response-level hallucination rates of **8.0% (Claude)**, **10.8% (ChatGPT)**, up to **20%+** on other models; citation errors **5.8%–25%+**. | `firstpagesage.com` (late 2026 benchmark summary) | Independent marketing/research benchmark; verify exact methodology before quoting | **Yes — directly** |
| 7 | **Missing offline evals** | Over **50%** of teams run AI agents in production, yet **fewer than 40%** run systematic offline evaluations to catch regressions/drift. | Secondary summary citing LangChain survey (`genai.qa`, 2025–2026) | Verify primary LangChain State of AI Agents report exact sample size | **Yes — directly** |
| 8 | **Real-world PR doc agent signal** | PostHog's public handbook states engineers co-own docs and use automated **"content writer agents"** (via Inkeep) to draft/iterate docs when PRs merge, while their Content team explicitly forbids AI-written blog filler. | `https://posthog.com/handbook` (verified 2026-12-23) | One company's public workflow (not universal prevalence) | **Yes — strongest qualitative proof!** |

*(Honest note: Secondary web-search summaries should be traced to primary PDFs/pages before placing in an investor deck or formal press release. We never fabricate primary sample sizes that search did not return.)*

---

## 2. Internal Verified Experiments (`~/brand-voice-eval`)
- **`EXP-002` (Audit of Dec 16 leaked run):** Naive blog scraping + prompt construction created **174/189 exact prompt-to-target copies** (`mean_prompt_target_4gram=0.9213`) and collapsed val loss to `0.0181` — real proof why teams need leakage gates.
- **`EXP-004` (Fair 3-way held-out benchmark, `n=12`, Meridian Cloud):**
  - Minimal prompting (`base_minimal`) failed **25%** of cases (`2/12` prohibited terms, `3/12` unverifiable claims, `3/12` truncations).
  - Strong prompting (`base_prompted`) hit **100%** pass (`0` errors) at **948 prompt tokens/case**.
  - Clean LoRA (`lora_tuned`, 28 train pairs) tied quality (`4.66` vs `4.66`) at `149` prompt tokens **only by heavily copying supplied fact bullets (`0.765` vs `0.290`)**.
- **`EXP-004` / `EXP-005` (Uncalibrated 7B judge failure):** Qwen2.5-7B-judge gave `{4: 12}` across all 5 criteria on `base_minimal` (`std=0.000`) — empirical proof that **uncalibrated small LLM judges cannot be trusted alone**.
- **`EXP-007` & `EXP-008` (Synthetic & unseen doc tests):** Deterministic checks caught `24/24` adversarial cases (`v2`) and `7/7` blocking + `5/5` unverified claims across 4 unseen multi-section docs in **`5.2–8.2 ms/doc`**.

---

## 3. Why This Problem Compounds Over Time
1. **Teams don't lack generation; they lack trustable verification.** Generating a draft takes 5 seconds; verifying it contains zero hype and zero stale flags takes 6–15 minutes of scarce senior-engineer time.
2. **Corrections vanish into Slack/PR comments.** Every time an editor deletes *"seamlessly"* or fixes *"128 MB → 64 MB"*, that knowledge dies inside one closed PR instead of becoming a permanent eval or rule.
3. **Every model upgrade resets fragile prompts.** Silent behavior drift breaks tone, length, and formatting rules without a versioned regression suite.
4. **Data governance & privacy push companies toward controlled pipelines.** Regulated and security-conscious orgs resist blindly sending internal release specs to unmanaged consumer chat UIs.

---

## 4. Customer-Specific ROI Framework (Illustrative Only — NOT Customer Results)
Use `roi_calculator.py` or `startup_strategy/founder_dashboard.html` (built-in interactive ROI calculator!) with **real discovery-call inputs**.

**Illustrative Example (User-Provided Assumptions, NOT Actual Savings):**
- `2,000` AI-assisted outputs/month × `6 min` manual correction = `200 hrs/month`
- At `$40/hr` loaded cost → **`$8,000/month`** gross editing burden

| Scenario | Assumed Burden Reduction | Gross Monthly Benefit | Less `$149/mo` SaaS | Net Monthly Value | Note |
|---|---:|---:|---:|---:|---|
| **Conservative** | `10%` | `$800` | `-$149` | **`+$651/mo`** | Deterministic hype/spec checks only |
| **Moderate** | `25%` | `$2,000` | `-$149` | **`+$1,851/mo`** | Rules + PR workflow + template fixes |
| **Optimistic** | `45%` | `$3,600` | `-$149` | **`+$3,451/mo`** | Requires Stage B feedback loop + prompt/model optimization |

*Discovery inputs to capture live:* (1) monthly PR/doc/changelog/support-draft count, (2) avg minutes spent checking tone + facts, (3) hourly loaded cost of reviewer, (4) # of factual/compliance incidents per year + rework cost, (5) current LLM API + prompt-maintenance spend, (6) existing tools (Vale/Grammarly/Writer/Braintrust).
