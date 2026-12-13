#!/bin/bash
# Export MLX LoRA adapters to GGUF for Ollama/vLLM serving
# Requires: llama.cpp (brew install llama.cpp)

set -e

# Config
MODEL_ID="mlx-community/Llama-3.1-7B-Instruct-4bit"
ADAPTER_DIR="finetune/output/lora-flyio-llama31-7b"
OUTPUT_DIR="finetune/output/gguf"
OUTPUT_NAME="flyio-llama31-7b-lora-q4_k_m.gguf"

echo "=== GGUF Export Pipeline ==="
echo "Base model: $MODEL_ID"
echo "Adapters: $ADAPTER_DIR"
echo "Output: $OUTPUT_DIR/$OUTPUT_NAME"

# 1. Check llama.cpp
if ! command -v llama-export &> /dev/null; then
    echo "ERROR: llama.cpp not found. Install: brew install llama.cpp"
    exit 1
fi

# 2. Convert MLX adapters to llama.cpp format
echo ""
echo "Step 1: Converting MLX adapters..."
python -c "
import mlx.core as mx
from mlx.utils import load_safetensors
from pathlib import Path

adapter_path = Path('$ADAPTER_DIR/adapters.safetensors')
weights = load_safetensors(adapter_path)

# Save as numpy for llama.cpp
import numpy as np
for name, weight in weights.items():
    np.save(f'$ADAPTER_DIR/{name}.npy', np.array(weight))
print('Saved adapter weights as .npy files')
"

# 3. Merge adapters into base model (llama.cpp can do this at runtime with --lora)
# For standalone GGUF, we need to merge. Use llama.cpp's merge capability.

echo ""
echo "Step 2: Downloading base model GGUF (if not cached)..."
mkdir -p "$OUTPUT_DIR"
BASE_GGUF="$OUTPUT_DIR/llama-3.1-7b-instruct-q4_k_m.gguf"

if [ ! -f "$BASE_GGUF" ]; then
    echo "Downloading base model GGUF..."
    # Use huggingface hub to download
    python -c "
from huggingface_hub import hf_hub_download
path = hf_hub_download(
    repo_id='bartowski/Llama-3.1-7B-Instruct-GGUF',
    filename='Llama-3.1-7B-Instruct-Q4_K_M.gguf',
    local_dir='$OUTPUT_DIR',
    local_dir_use_symlinks=False
)
print(f'Downloaded to {path}')
"
    mv "$OUTPUT_DIR/Llama-3.1-7B-Instruct-Q4_K_M.gguf" "$BASE_GGUF"
fi

# 4. Merge LoRA into GGUF using llama.cpp
echo ""
echo "Step 3: Merging LoRA adapters into GGUF..."
MERGED_GGUF="$OUTPUT_DIR/$OUTPUT_NAME"

llama-export \
    --model "$BASE_GGUF" \
    --lora "$ADAPTER_DIR" \
    --output "$MERGED_GGUF" \
    --lora-scale 1.0

if [ $? -ne 0 ]; then
    echo "ERROR: Merge failed. Trying alternative method..."
    # Alternative: use python script
    python -c "
from llama_cpp import Llama
llama = Llama(model_path='$BASE_GGUF', n_gpu_layers=-1)
llama.load_lora('$ADAPTER_DIR/adapters.safetensors')
llama.save_model('$MERGED_GGUF')
print('Merged via llama-cpp-python')
"
fi

# 5. Verify
echo ""
echo "Step 4: Verifying merged model..."
llama-cli -m "$MERGED_GGUF" -p "### Instruction:\nWrite a one-sentence pitch for Fly.io.\n\n### Response:\n" -n 50 --temp 0.7

echo ""
echo "=== Done ==="
echo "Merged GGUF: $MERGED_GGUF"
echo ""
echo "To serve with Ollama:"
echo "  1. Create Modelfile (see serve/ollama_modelfile)"
echo "  2. ollama create flyio-llama31-7b -f serve/ollama_modelfile"
echo "  3. ollama run flyio-llama31-7b"
echo ""
echo "To serve with vLLM:"
echo "  vllm serve $MERGED_GGUF --host 0.0.0.0 --port 8000"