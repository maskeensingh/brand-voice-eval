# 15 — Complete Organic Marketing & Future Paid Ads Strategy

**Budget constraint:** **`$0` paid spend right now.** Focus 100% on founder-led organic distribution and building in public with **real, verified experiments** (including our failures!).

---

## 1. Platform-Specific Organic Playbook

| Platform | Audience | What to Post | Cadence | Conversion Move | Kill Switch |
|---|---|---|---|---|---|
| **LinkedIn** | DevRel, Head of Content, VP DX, Founders | Honest teardown posts (*"Why our LoRA lost to prompting"*, *"174/189 leaked examples"*, `128 MB` vs `64 MB` demo) | 3×/wk | DM engaged commenters w/ free 3-doc audit | <2% engagement after 30 posts |
| **X (Twitter)** | DevTools founders, indie hackers, AI engineers | Short data threads, GIFs of CLI catching hype + contradictions, build-in-public logs | 5×/wk | Reply to AI-docs threads w/ value (no link spam) | <5 meaningful replies/mo |
| **Hacker News** | Skeptical senior engineers & CTOs | `Show HN` open-source leakage detector + honest ML benchmark write-up | 1× milestone | GitHub link + email for free audit | Never spam |
| **Reddit** | `r/technicalwriting`, `r/LocalLLaMA`, `r/MachineLearning`, `r/SaaS` | Technical postmortems (leakage, anchor bias, negation bug) — zero self-promo pitch | 2×/mo | Offer repo when asked | Any mod warning |
| **Product Hunt** | Early adopters, startup founders | Launch *VoiceQA OSS PR Linter* once 2–3 real users test it | 1× post-pilot | Free 3-doc audit CTA | N/A |
| **Indie Hackers** | Solo founders, bootstrapped SaaS | Transparent `$0 → first $249 pilot` revenue log | 2×/mo | Feedback + agency intros | Low relevance |
| **GitHub** | Developers, tech writers | Keep repo crisp, honest README, reusable GitHub Action, MIT license | Continuous | Issue/Discussion feedback → call | N/A |
| **Hugging Face** | Open-weight ML community | Publish **synthetic MIT `meridian-cloud` leak-free eval dataset** card | 1× milestone | Link back to `voiceqa` harness | Low conversion alone |
| **YouTube** | Technical buyers searching demos | 60s explainer + 5-min teardown videos | 1×/2 wk | Link in description to audit | Low volume early |
| **Newsletters** | DevRel/AI-eng readers | Pitch guest teardown to AI/DevRel newsletters (e.g., *Latent Space*, *TLDR AI*, *DevRel Weekly*) | 2 pitches/mo | Credibility + inbound | N/A |
| **Slack/Discord** | Write the Docs, DevRel Collective, MLOps | Answer docs/eval questions genuinely (never drop cold links) | 2×/wk | Warm DM after helping | Zero spam |
| **Agency Partnerships** | B2B tech content agencies | Pitch white-label multi-client YAML pack (`5+` brand voices) | 3/wk | Free audit on 1 sample | Low reply after 15 |
| **Founder Communities** | YC-style / India SaaS / AI founder groups | Trade discovery interviews with fellow founders shipping docs | 2/wk | Mutual feedback + referrals | N/A |

---

## 2. Draft Marketing Assets (DO NOT PUBLISH AUTOMATICALLY)

### A. 3 Technical Blog Post Outlines / Drafts
1. **"How We Caught 174/189 Data Leaks in Our Own LoRA Pipeline (And Why We Almost Shipped a Copy Machine)"** — Walk through `extract_training_pairs.py`, `val_loss=0.0181` red flag, building `voiceqa/leakage.py` with tech-term masking, and releasing the honest archive.
2. **"We Thought LoRA Beat Prompting. On Our Fair Test, It Just Copied the Input Bullets."** — Publish `EXP-004` / `EXP-005` numbers (`4.66` vs `4.66`, `mean_fact_4gram = 0.765` vs `0.290`, warm-up latency normalization, cloud prompt-caching nuance).
3. **"Why Our Small LLM Judge Scored Every Bad Output 4/5 (And How We Caught the Anchor Bias)"** — Show `{4: 12}` collapse, removing numeric example anchors, and pairing deterministic checks with blind human QWK calibration.

### B. 3 Short Video Scripts (30–45s each)
- **Video 1 (The Leakage Trap):** *"If your fine-tuning validation loss hits 0.018, stop celebrating. Ours hit 0.018 because our script pasted the answer inside the prompt. Here's the open-source check that catches it in 1 second."*
- **Video 2 (The 128 MB Bug):** *"AI drafts don't sound wrong—they just quietly change your 64 MB buffer to 128 MB. Watch VoiceQA block the hype, quote the exact spec, and stay silent when a caveat is negated."*
- **Video 3 (Own Your Intelligence):** *"You're spending hours every week fixing AI slop in PRs—and every edit disappears when the PR closes. Turn specs + rules + edits into checks and assets your company actually owns."*

### C. 2 Educational Case Studies (Self-Experiments — Explicitly NOT Customer Cases!)
1. **Self-Audit Case Study #1 — Meridian Cloud (Synthetic):** How separating `task` from `facts` and adding leakage/copying checks changed a misleading `2.73 → 3.27` win into an honest `4.66` tie.
2. **Self-Audit Case Study #2 — 4 Unseen Markdown Docs (`EXP-008`):** How deterministic checks caught `7/7` blocking issues and `5/5` unverified claims in `5.2–8.2 ms` — plus the 3 noisy UX flaws we fixed in Phase 6.

### D. Hacker News Draft (`Show HN`)
- **Title:** `Show HN: VoiceQA – Open-source PR linter for AI docs (fact conflicts + leakage checks)`
- **Body:** Honest 4-paragraph post: built local QLoRA pipeline → discovered our own `174/189` leaked examples → ran fair test where prompting tied LoRA (`4.66` vs `4.66`) → pivoted to deterministic spec-grounded Markdown PR checks + leakage gate (`41` tests, MIT). Explicitly invites roasting on false positives!

### E. Product Hunt Launch Draft
- **Tagline:** `Catch AI hype & spec contradictions before your docs PR merges.`
- **First comment:** Share the honest origin story (no fake testimonials, link GitHub + free 3-doc audit).

### F. Founder Introduction + OSS Distribution + Referral Strategy
- **Founder intro:** Solo technical founder in India building transparent, eval-first AI QA tools locally on an M3 Pro (no cloud burn, open-source core).
- **OSS distribution:** Publish `voiceqa` core CLI + GitHub Action + Meridian Cloud dataset under MIT so devs can run locally in 60 seconds; monetize managed onboarding, custom brand bundles, Team SaaS, and Stage C model ownership.
- **Referral loop:** After every positive pilot or free audit, ask for **1 intro** to another Docs/DevRel lead — offer `$50` credit / free extra brand profile for any converted referral.

---

## 3. Future Paid Advertising Strategy (**DO NOT SPEND `$1` YET!**)

### Researched B2B SaaS Paid Benchmarks (2025–2026)
| Channel | Avg CPC | Avg CPL | Best Role | Verdict for VoiceQA |
|---|---:|---:|---|---|
| **Reddit Ads** | `$0.50–$3.00` | `$50–$150+` | DevTools awareness (`r/devops`, `r/technicalwriting`) | Test **first** when budget unlocks |
| **X Ads** | `$0.95–$3.45` | `$100–$300+` | Retargeting founders/devs | Good secondary retargeting |
| **Google Search** | `$5.00–$14.00` | `$140–$350` | High-intent (`Vale alternative`, `AI docs linter`) | High intent, pricey clicks |
| **LinkedIn Ads** | `$8.00–$15.72` | `$120–$380` | Exact titles (Head of DevRel/Docs) | Only viable once ACV ≥ `$300–$500/mo` |

- **Mandatory thresholds BEFORE spending paid ad money:** (1) ≥`5` paying customers, (2) proven landing page → audit conversion ≥`3%`, (3) known organic close rate & payback < `6 months`, (4) dedicated test cap (`$300` max on Reddit/Search).
- **Sample Ad Copy (Future):** *"AI drafted your changelog. It also changed 64 MB to 128 MB. Run a 6 ms GitHub PR check that quotes the exact spec before merge — try free on 3 docs."*
