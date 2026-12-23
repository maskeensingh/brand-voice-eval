# 20 — Y Combinator Application Draft (Evidence-Based, Zero Fabrication)

> **Important:** Separate **actual traction** (`0` paying customers today!) from **targets**. Do **not** submit fabricated metrics, customers, or YC claims.

---

- **What does your company do? (50 chars)**
  Evidence-grounded QA & ownership for company AI.
- **Describe your company (1–2 sentences):**
  VoiceQA turns a company's product specs, brand rules, and human edits into automated quality checks, versioned evaluation datasets, and—when prompting hits a ceiling—portable fine-tuned model artifacts. We start with DevTools documentation, changelogs, and release-note PRs.
- **What problem are you solving?**
  Every team is letting LLMs and agents draft technical content. Those drafts silently sneak in generic hype, stale version numbers, and unverified compliance claims—forcing senior engineers to manually rewrite the same mistakes every week while their edits disappear inside closed PRs.
- **What is your unique insight?**
  Everyone assumes "Own Your Intelligence" starts with fine-tuning open-weight models. When we built a fair leak-free benchmark ourselves, we caught **174/189 leaked copies** in our first scraper and watched **strong prompting tie a 28-pair LoRA (`4.66` vs `4.66`)** because the LoRA copied input bullets (`0.765` vs `0.290`). The durable moat is the **evaluation suite, contradiction checker, and captured human corrections**—fine-tuning is only an upgrade step once prompting hits a ceiling.
- **Why now?**
  (1) Teams are adopting PR-triggered doc agents (e.g., PostHog's public handbook confirms automated content-writer agents on PR merges). (2) Frontier models rotate every 3–6 months, breaking fragile prompts. (3) Open-weight models (Qwen/Llama) now run 4-bit QLoRA locally on a laptop for `$0`, making portability practical.
- **How far along are you? (HONEST)**
  Working open-source/local MVP (`41/41` tests passing), deterministic brand & factuality linter (`5.2–8.2 ms/doc` on unseen synthetic docs), multi-reviewer blind calibration UI, leakage detector, clean MLX QLoRA pipeline, and 50 researched prospects. **`0` paying customers, `$0` revenue, judge calibration pending real human reviewers.**
- **Who are your competitors & what do you understand that they don't?**
  Vale (free regex, zero fact-checking), Braintrust/LangSmith/Promptfoo (built for ML app builders, not docs/content PR flows), Writer/Acrolinx (heavy enterprise platforms forcing lock-in). We stay lightweight, Git-native, model-agnostic, and spec-grounded.
- **How will you make money?**
  Bottom-up SaaS: Free 3-doc audit → `$99` diagnostic → `$249` founding 2-week pilot → `$149–$299/mo` Team PR gate → `$499+/mo` private deployment & custom model ownership (Stage B/C expands ACV to `$24K–$60K/yr` across multiple AI workflows).
- **Why are you the right founder?**
  Solo technical founder who shipped the entire ML eval, QLoRA, security, API, and CI stack locally on an M3 Pro with `$0` cloud spend—and had the discipline to invalidate my own leaked `2.73 → 3.27` result and publish the truth instead of cherry-picking benchmarks.
- **What would materially strengthen this application in 30 days?**
  (1) `10–15` real discovery interviews with exact pain quotes, (2) `2–3` paying founding pilots (`$249`), (3) **Tier 3 independent evaluation** on real customer PRs (replacing synthetic scores!), and (4) **2-reviewer human QWK calibration** on real outputs.

## One-Minute Founder Video Script
*"Hi, I'm `{Your Name}`, building VoiceQA. Companies are letting AI draft docs and changelogs, and senior engineers waste hours every week stripping hype and catching wrong numbers like `128 MB` instead of `64 MB`. Worse, every edit disappears when the PR closes. I built an open-source PR linter and evaluation pipeline on my MacBook with zero cloud spend. When I benchmarked fine-tuning fairly, I caught 174 leaked examples in my own prototype and watched prompting tie a small LoRA—so I pivoted to the real foundation: spec-grounded QA, owned evaluation datasets, and portable model artifacts. I have 41 tests passing, 50 targeted DevTools teams, and zero revenue yet—this month is all about closing our first paying founding pilots."*

## Two-Minute Demo Script
Use **Scenes 1 → 2 → 4 → 6 → 7** from [`12_DEMO_PLAYBOOK.md`](12_DEMO_PLAYBOOK.md): live `128 MB` vs `64 MB` contradiction citation + `Unverified` claim distinction + `.md` report export + honest LoRA tie + `brand.yaml` ownership.
