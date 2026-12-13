#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
if [ ! -x .venv/bin/python ]; then "$PYTHON" -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt --quiet
PY=.venv/bin/python
stage=starting
trap '"$PY" eval/update_status.py "$stage" failed; "$PY" eval/update_status.py background_jobs stopped' ERR
"$PY" eval/update_status.py background_jobs running
for stage in sources model_download baseline training tuned scoring report; do
 "$PY" eval/update_status.py "$stage" pending
done
stage=sources
"$PY" eval/verify_sources.py
"$PY" eval/update_status.py "$stage" complete
stage=model_download
"$PY" finetune/download_model.py
"$PY" eval/update_status.py "$stage" complete
export HF_HUB_OFFLINE=1
stage=baseline
"$PY" eval/generate_outputs.py --output eval/baseline_outputs.json
"$PY" eval/update_status.py "$stage" complete
stage=training
"$PY" finetune/train_lora.py --config finetune/config.yaml
"$PY" eval/update_status.py "$stage" complete
stage=tuned
"$PY" eval/generate_outputs.py --adapter finetune/output/lora-flyio-qwen25-7b --output eval/tuned_outputs.json
"$PY" eval/update_status.py "$stage" complete
stage=scoring
for mode in baseline tuned; do
 "$PY" eval/score_heuristic.py --outputs "eval/${mode}_outputs.json" --set eval/golden_set.jsonl --rubric eval/rubric.yaml --output "eval/${mode}_results.json"
done
"$PY" eval/update_status.py "$stage" complete
stage=report
"$PY" eval/report.py --baseline eval/baseline_results.json --tuned eval/tuned_results.json --output demo/comparison.md
"$PY" eval/update_status.py "$stage" complete
stage=gguf_export
if [ "${EXPORT_GGUF:-0}" = 1 ]; then
 bash finetune/quantize.sh
 "$PY" eval/update_status.py "$stage" complete
else
 "$PY" eval/update_status.py "$stage" 'not requested; set EXPORT_GGUF=1'
fi
"$PY" eval/update_status.py background_jobs complete
printf 'Completed. Read demo/comparison.md\n'
