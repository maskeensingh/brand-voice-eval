# Archived Historical Runs

These files are preserved unmodified as evidence of earlier pipeline runs. Do not overwrite them.

## `2026-12-13_initial_run/`
- First end-to-end local MLX QLoRA run on `mlx-community/Qwen2.5-7B-Instruct-4bit` using 20 Fly.io metadata-based cases (`14 train / 2 validation / 4 heldout`).
- **Outcome:** Failed quality gate. Held-out mean fell from `2.9125` to `2.175`, and `20/20` tuned outputs hit the 320-token cap with repetition and contradictory recommendations.
- **Note:** `finetune/output/lora-flyio-qwen25-7b/gguf/model-q4_k_m.gguf` and Ollama model `flyio-pilot-smoke` were exported from this failed run (runtime smoke test only, never quality-approved).

## `2026-12-16_leaked_run/`
- Retrain using `finetune/extract_training_pairs.py` over scraped Fly.io blog posts (`151 train / 18 validation / 20 heldout`).
- **Outcome: INVALIDATED.** Audit discovered severe prompt-to-target data leakage (`response = paragraphs[0]` pasted verbatim into `Source notes:` inside `prompt`), causing validation loss to collapse to `0.0181` and the model to copy `Source notes:` verbatim.
- Baseline vs. tuned comparison was also invalid: different prompts (`81.75` vs `150.65` mean prompt tokens) and different temperatures (`0` vs `0.7`).
- `PILOT_WRITEUP_pre_rebuild.md` and `README_pre_rebuild.md` preserve the pre-rebuild narrative for reference. Do **not** cite `2.73 → 3.27` as a valid result.
