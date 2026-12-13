#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
BASE=mlx-community/Qwen2.5-7B-Instruct-4bit
OUT=finetune/output/lora-flyio-qwen25-7b
LLAMA_CPP="${LLAMA_CPP:-.third_party/llama.cpp}"
[ -f "$OUT/adapters.safetensors" ] || { echo 'Train first.'; exit 1; }
[ -f "$LLAMA_CPP/convert_hf_to_gguf.py" ] || { echo 'Set LLAMA_CPP to a llama.cpp checkout; see README.'; exit 1; }
[ -x "$LLAMA_CPP/build/bin/llama-quantize" ] || { echo 'Build llama-quantize first; see README.'; exit 1; }
mkdir -p "$OUT/gguf"
"$PY" -m mlx_lm fuse --model "$BASE" --adapter-path "$OUT" --save-path "$OUT/fused" --dequantize
"$PY" "$LLAMA_CPP/convert_hf_to_gguf.py" "$OUT/fused" --outfile "$OUT/gguf/model-f16.gguf" --outtype f16
"$LLAMA_CPP/build/bin/llama-quantize" "$OUT/gguf/model-f16.gguf" "$OUT/gguf/model-q4_k_m.gguf" Q4_K_M
