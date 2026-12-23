# 24 — Risk & Assumptions Register

| # | Assumption / Risk | Impact | Likelihood | Status | Mitigation / Validation Test |
|---:|---|---|---|---|---|
| 1 | **Docs/DevRel pain is strong enough to pay `$149–$299/mo`** | Critical | High | **UNVALIDATED** | 10–15 Mom-Test discovery calls + `$249` pilot test |
| 2 | **Synthetic stress-test scores generalize to messy real PRs** | Critical | High | **UNVALIDATED** | Run Tier 3 `INDEPENDENT_EVAL_PROTOCOL.md` on first pilot's real PRs |
| 3 | **Small local 7B judge matches human ratings** | High | High | **DISPROVEN (EXP-004)** | Mitigated w/ deterministic rules + anchor removal; awaiting 2 human reviewers |
| 4 | **Small-N LoRA beats strong prompting** | High | High | **DISPROVEN at N=28 (`EXP-004`)** | Recommend prompting + QA first; only fine-tune at N≥150–300+ when ROI>0 |
| 5 | **Competitors (Vale, Mintlify Agent, Braintrust) bundle this feature** | High | Med | Open | Differentiate via spec-vs-draft contradiction checks + model neutrality + owned eval sets |
| 6 | **Security gap (`auth_enabled: false` default) leaks customer data** | Critical | Low (if local) | Mitigated locally | Never host publicly until `MIN_SECURITY_PLAN.md` checklist is 100% done |
| 7 | **Solo founder in India faces cold-outreach trust friction w/ US buyers** | Med | Med | Open | Lead w/ open-source repo, zero-risk local execution, transparent benchmarks, IST/EST overlap |
| 8 | **Unverified secondary market stats weaken YC credibility** | Med | Med | Mitigated | Label secondary stats explicitly; pull primary PDFs before YC submission |
| 9 | **Pricing too high (`$4,000`) stalls early learning** | High | High | Mitigated | Reset founding pilot to **`$249`** for first 5 teams |
| 10 | **Legal/IP exposure from legacy Fly.io scraped text** | High | Low | Mitigated | Kept `finetune/scraped/` & verbatim outputs gitignored; public demos use 100% MIT synthetic brands |
| 11 | **Scope creep into endless engineering instead of selling** | Critical | High | Active risk | Strict freeze: zero new features unless a paying prospect hits a concrete blocker |
