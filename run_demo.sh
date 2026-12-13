#!/bin/bash
# One-shot demo runner for portfolio (uses Linear/Fly.io placeholder data)
# Run from repo root: ./run_demo.sh

set -e

echo "=== Brand Voice Evaluation Demo ==="
echo "Repo: $(pwd)"
echo ""

# 0. Check prerequisites
echo "0. Checking prerequisites..."
command -v ollama >/dev/null || { echo "Install ollama: brew install ollama"; exit 1; }
command -v python3 >/dev/null || { echo "Python3 required"; exit 1; }
pip show mlx-lm pyyaml rich >/dev/null 2>&1 || { echo "Install deps: pip install mlx-lm pyyaml rich"; exit 1; }
echo "✓ Prerequisites OK"

# 1. Pull judge model
echo ""
echo "1. Pulling judge model (llama3.1:7b-instruct-q4_K_M)..."
ollama pull llama3.1:7b-instruct-q4_K_M

# 2. Baseline evaluation
echo ""
echo "2. Running BASELINE evaluation (prompted Llama-3.1-7B)..."
python eval/score.py \
  --model llama3.1:7b-instruct-q4_K_M \
  --judge-model llama3.1:7b-instruct-q4_K_M \
  --set eval/golden_set.jsonl \
  --output eval/baseline_results.json

# 3. Fine-tune (this takes 2-3 hours)
echo ""
echo "3. Fine-tuning LoRA (2-3 hours on M3 Pro 18GB)..."
echo "   This will run in background. Check finetune/output/ for progress."
python finetune/train_lora.py --config finetune/config.yaml &
TRAIN_PID=$!
echo "   Training PID: $TRAIN_PID"
echo "   Wait for completion, then run step 4-6 manually:"
echo "   ./finetune/quantize.sh"
echo "   ollama create flyio-llama31-7b -f serve/ollama_modelfile"
echo "   python eval/score.py --model flyio-llama31-7b --judge-model llama3.1:7b-instruct-q4_K_M --set eval/golden_set.jsonl --output eval/tuned_results.json"
echo "   python eval/report.py --baseline eval/baseline_results.json --tuned eval/tuned_results.json --output demo/comparison.md"

# 4. Show baseline results immediately
echo ""
echo "4. Baseline results ready. Generating interim report..."
python eval/report.py \
  --baseline eval/baseline_results.json \
  --tuned eval/baseline_results.json \
  --output demo/baseline_only.md 2>/dev/null || true

echo ""
echo "=== Next Steps ==="
echo "1. Wait for training to complete (check: ls -la finetune/output/lora-flyio-llama31-7b/adapters.safetensors)"
echo "2. Run: ./finetune/quantize.sh"
echo "3. Run: ollama create flyio-llama31-7b -f serve/ollama_modelfile"
echo "4. Run: python eval/score.py --model flyio-llama31-7b --judge-model llama3.1:7b-instruct-q4_K_M --set eval/golden_set.jsonl --output eval/tuned_results.json"
echo "5. Run: python eval/report.py --baseline eval/baseline_results.json --tuned eval/tuned_results.json --output demo/comparison.md"
echo ""
echo "Training running in background (PID: $TRAIN_PID)."
echo "Tail logs: tail -f /tmp/mlx_train.log 2>/dev/null || echo 'No log file yet'"