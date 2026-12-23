# 13 — Sales Objection Handling & Honest Technical Comparison

## 1. Tough Customer Objections (Honest, Non-Defensive Answers)

| Objection | Straight Answer |
|---|---|
| **"Why can't I just use a system prompt?"** | You should start there! Our own fair benchmark proved a strong system prompt (`base_prompted`) **tied** a tiny LoRA (`4.66` vs `4.66`). Prompts break down when 10 writers/agents prompt differently, models update silently, or you need a deterministic CI gate + audit log. |
| **"Why can't I just use ChatGPT or Claude?"** | Keep using them to *draft*! VoiceQA sits **after** drafting to check brand rules, catch spec contradictions with exact source quotes, and export audit reports inside GitHub PRs. |
| **"Why not just upload a brand guide?"** | Brand guides tell models *what you wish*; they don't verify output *after* generation. Even great models still slip in banned buzzwords or unsupported stats on long docs. |
| **"Why not use RAG?"** | RAG improves retrieval during generation, **not** post-generation enforcement or regression testing. Our research found naive RAG still hallucinates; deterministic + spec-grounded QA catches what RAG misses. |
| **"Why not use Vale / Promptfoo / Braintrust?"** | Vale is awesome (and free!) for regex style rules — it doesn't compare drafts against release specs to catch `128 MB` vs `64 MB` or `"supports X"` vs `"does not support X"`. Promptfoo/Braintrust are developer eval frameworks built for AI app builders; VoiceQA is turnkey for docs/content PR workflows + brand specs. |
| **"Why not fine-tune the model myself?"** | Totally viable if you have clean, leak-free data and ML bandwidth! We open-source the leakage detector and MLX trainer. Most teams pay for convenience, evaluation discipline, and avoiding silent traps like our own Dec 16 leakage bug (`174/189` copied examples). |
| **"Why trust a small solo startup?"** | Fair! That's why the pilot runs **locally or inside your own GitHub Actions**, costs `$249` with zero lock-in, and gives you full ownership of every YAML config, eval set, and report. |
| **"Will the model become outdated?"** | Models do; **eval suites and clean datasets don't**. When Qwen/Llama/Claude upgrades, you swap the model pointer, rerun your golden suite, and keep your accumulated intelligence. |
| **"Who owns the data?"** | **You do — 100%.** We never train on customer content without explicit consent, and never commit customer files to public repos. *(Note: adapters depend on the chosen base model's license, e.g. Apache 2.0 for Qwen2.5.)* |
| **"Can we stop using your platform?"** | Yes — export `brand.yaml`, `rubric.yaml`, `examples.jsonl`, and `.md/.json` reports anytime. Zero proprietary lock-in. |
| **"Is this actually cheaper?"** | On deterministic rules (`~6 ms/doc`), compute is literally `$0`. Whether it beats manual editing depends on **your** real docs/month × minutes saved (we calculate it honestly with you in `roi_calculator.py`). |

---

## 2. Fair Approach Comparison Matrix

| Approach | Quality | Consistency | Edit Time | Factual Accuracy | Latency | Inference Cost | Train Cost | Portability | Maint. Effort | Best When |
|---|---|---|---|---|---|---|---|---|---|---|
| **Basic prompting** | Low–Med | Low | High | Low–Med | Fast | Low | `$0` | High | Low | One-off brainstorming |
| **Optimized + few-shot prompt** | **High** | Med–High | Med | Med–High | Med (`948` ptok in `EXP-004`) | Med (lower w/ caching) | `$0` | High | Med | First step for almost everyone! |
| **RAG + prompting** | High | Med | Med | Med–High (depends on chunks) | Med–Slow | Med–High | Low | Med | High | Large changing knowledge base |
| **Fine-tuning (LoRA)** | High *(only w/ 150–300+ clean ex.)* | High | Low–Med | Risk of copying/forgetting if small N! | **Fast uncached** (`43.9 ms/tok` local) | Low (self-hosted) | Med | Adapter-tied to base | High | High volume, strict privacy, uncached prompts |
| **Eval + Enforcement (`VoiceQA`)** | Preserves best | **Very High** | **Low** | **High on hard/num conflicts** | **`5–8 ms` det.** | **`~$0` det.** | `$0` | **Very High** | Low–Med | Any team using AI to ship public docs/copy |
| **Hybrid (Best Prompt + QA + Optional LoRA)** | **Highest** | **Very High** | **Lowest** | **Highest** | Fast | Low–Med | Only when ROI>0 | **Very High** | Med | **Our recommended Stage B/C architecture** |
