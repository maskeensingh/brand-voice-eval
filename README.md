# Brand Voice Evaluation & Fine-Tuning Harness

**Portfolio demo for "Brand-Voice Evaluation & Fine-Tuning Pilot" service.**  
Target: B2B SaaS companies producing high-volume content who hate generic AI voice.

---

## What This Repo Demonstrates

| Component | Purpose |
|-----------|---------|
| `eval/rubric.yaml` | 4-criterion rubric (concision, product_opinion, technical_specificity, anti_fluff) weighted for Fly.io voice |
| `eval/golden_set.jsonl` | 20 evaluation cases from Fly.io blog (placeholder — replace with prospect's content) |
| `eval/score.py` | Runs LLM-as-judge evaluation via local Ollama (calibrated, outputs JSON) |
| `eval/report.py` | Generates baseline vs. fine-tuned comparison report (markdown) |
| `finetune/train_lora.py` | MLX LoRA training optimized for M3 Pro 18GB (4-bit 7B models) |
| `finetune/config.yaml` | Training hyperparameters (seq_len=1024, batch=1, grad_accum=8) |
| `finetune/quantize.sh` | Exports merged GGUF for Ollama/vLLM serving |
| `serve/ollama_modelfile` | Ollama modelfile with Fly.io system prompt |
| `serve/vllm_config.yaml` | vLLM production serving config |

---

## Quick Start (Mac M3 Pro 18GB)

### 1. Install Dependencies
```bash
# MLX, Ollama, llama.cpp
pip install mlx-lm ollama pyyaml rich
brew install ollama llama.cpp
```

### 2. Pull Base Models (Ollama for judging, MLX for training)
```bash
# Judge model (7B 4-bit ~4.5 GB)
ollama pull llama3.1:7b-instruct-q4_K_M

# Training base (MLX community 4-bit)
# Auto-downloaded by mlx-lm on first run
```

### 3. Prepare Training Data
```bash
# Replace golden_set.jsonl with prospect's content (20-50 cases)
# Format: {"input": "...", "expected_output": "...", "metadata": {}}
cp eval/golden_set.jsonl finetune/train.jsonl
# Edit finetune/train.jsonl with real examples
```

### 4. Run Baseline Evaluation
```bash
python eval/score.py \
  --model llama3.1:7b-instruct-q4_K_M \
  --judge-model llama3.1:7b-instruct-q4_K_M \
  --set eval/golden_set.jsonl \
  --output eval/baseline_results.json
```

### 5. Fine-Tune LoRA (2-3 hours on M3 Pro 18GB)
```bash
# Edit finetune/config.yaml if needed (model, epochs, etc.)
python finetune/train_lora.py --config finetune/config.yaml
```

### 6. Export GGUF
```bash
chmod +x finetune/quantize.sh
./finetune/quantize.sh
# Output: finetune/output/gguf/flyio-llama31-7b-lora-q4_k_m.gguf
```

### 7. Serve & Evaluate Tuned Model
```bash
# Option A: Ollama (easiest)
ollama create flyio-llama31-7b -f serve/ollama_modelfile
ollama run flyio-llama31-7b  # Test interactively

# Option B: vLLM (production)
# vllm serve --config-file serve/vllm_config.yaml  # Requires Linux GPU

# Evaluate tuned model
python eval/score.py \
  --model flyio-llama31-7b \
  --judge-model llama3.1:7b-instruct-q4_K_M \
  --set eval/golden_set.jsonl \
  --output eval/tuned_results.json
```

### 8. Generate Comparison Report
```bash
python eval/report.py \
  --baseline eval/baseline_results.json \
  --tuned eval/tuned_results.json \
  --output demo/comparison.md
```

### 9. Deliver to Prospect
```bash
cat demo/comparison.md
# Send this + GGUF + modelfile + runbook
```

---

## Memory Budget (M3 Pro 18GB Unified)

| Component | Memory |
|-----------|--------|
| Base model (4-bit 7B) | ~4.5 GB |
| Activations (batch=1, seq=1024) | ~2.5 GB |
| LoRA gradients + optimizer | ~1.5 GB |
| Ollama judge model (separate process) | ~4.5 GB |
| **Total Peak** | **~13 GB** |
| Headroom (OS, browser) | ~5 GB |

**If OOM:** Reduce `max_seq_length` to 512 in config.yaml, or `lora.layers` to 8.

---

## For Prospect Delivery

### What You Give Them
1. **`comparison.md`** — Executive summary, per-criterion scores, cost/latency table, verdict
2. **`flyio-llama31-7b-lora-q4_k_m.gguf`** — Quantized model weights
2. **`ollama_modelfile`** — Ready-to-serve Ollama config
3. **`vllm_config.yaml`** — Production vLLM config
4. **Runbook** — Deployment, monitoring, rollback procedure

### Runbook Template
```markdown
## Deployment
1. Copy GGUF to server
2. `ollama create client-model -f ollama_modelfile`
3. `ollama run client-model` (test)
4. Configure reverse proxy (nginx) → localhost:11434

## Monitoring
- Log weighted_score on 10% of production outputs weekly
- Alert if pass_rate drops >10% from baseline

## Rollback
- `ollama rm client-model`
- `ollama create client-model -f base_modelfile` (base model modelfile)
- Zero code changes (OpenAI-compatible API)
```

---

## Adapting for a New Prospect

1. **Scrape their content** (blog, docs, support) → 20-50 pieces
2. **Build golden_set.jsonl** — input=prompt, expected_output=their actual content
3. **Identify 3 "perfect" examples** — define their voice
4. **Adjust rubric.yaml** — tune criteria weights for their voice
5. **Run pipeline** — same commands, new results

---

## Service Scope (What You Sell)

| Phase | Deliverable | Timeline |
|-------|-------------|----------|
| **Week 1** | Evaluation harness + baseline benchmark | 3 days |
| **Week 2** | Fine-tuned 7B LoRA + comparison report + deployment package | 4 days |
| **Total** | **$4,000 fixed** | **2 weeks** |

**Go/No-Go:** If baseline ≥ tuned, you say so. Client pays for evaluation. Honest, referable.

---

## License
MIT — Use for your own client work. Attribution appreciated.