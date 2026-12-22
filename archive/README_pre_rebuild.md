# Brand Voice Evaluation & Fine-Tuning Pilot

A local, open-source demonstration of a $4,000 / two-week B2B SaaS voice pilot, using attributed Fly.io writing as reference material. No paid API keys, cloud accounts, or hosted compute are required. Fly.io is not a sponsor or client of this demo.

## Current execution status

The complete local pipeline has run successfully: verified Qwen2.5 7B weights, baseline generation, three training epochs, tuned generation, scoring, reporting, and Q4_K_M export. All seven implementation tests pass. The 20 source URLs and short excerpts were verified.

**Quality result: do not deploy the tuned model.** Held-out mean score fell from **2.913 to 2.175**, and all 20 tuned outputs reached the 320-token generation cap. Spot checks show repeated sentences and contradictory recommendations. This demo demonstrates a working evaluation gate that rejects a failed fine-tuning run; it does not demonstrate a successful brand-voice model.

Training took 76.3 seconds with 4.99 GB peak MLX allocations on this dataset (longest training sequence: 209 tokens). The exported GGUF also passed a local Ollama load-and-generate smoke test; this confirms runtime compatibility, not output quality. Its temporary server was stopped. See `demo/comparison.md` for measured scores and timings, `demo/serving_smoke.json` for the serving check, and `demo/artifacts.json` for local artifact hashes. API/cloud spend was $0. No performance or cost improvement is claimed.

## Quick start

On an Apple Silicon Mac with 18 GB unified memory, Python 3.11, and sufficient free disk space:

```bash
git clone https://github.com/maskeensingh/brand-voice-eval.git
cd brand-voice-eval
PYTHON=python3.11 ./run_demo.sh
```

The runner saves model downloads in resumable byte ranges and verifies the pinned SHA256 before loading. If a network error interrupts downloading, rerun the same command to reuse completed ranges. Tokenizer and configuration files use the standard Hub client; after downloading, inference and training run with `HF_HUB_OFFLINE=1`.

The runner installs pinned Python dependencies into `.venv`, verifies sources, downloads the publicly available Qwen2.5 7B 4-bit weights, generates a real baseline, trains for three epochs, reloads the adapter, generates tuned outputs, scores both, and writes `demo/comparison.md`. It waits for each stage and stops on errors. Initial model download is roughly 4–5 GB. No training or inference service is called. Existing hardware, electricity, and internet are not priced as zero-cost resources.

For this workstation, Python is available at `/Users/maskeensingh/.pyenv/versions/3.11.5/bin/python3`. A clean clone can use any compatible Python 3.11 installation. Avoid other memory-heavy workloads during training. The measured MLX allocation in the report is not total system memory; 8.5 GB is not a guaranteed peak.

## What is measured

`baseline_outputs.json` and `tuned_outputs.json` contain actual local generations from the same 7B base, with and without adapters. Their `.meta.json` sidecars record prompt/output tokens, elapsed time, seed, model, adapter, truncation, and input hashes. Greedy decoding and identical source-grounded prompts isolate the adapter intervention. These are not hand-written marketing examples presented as model output. Prior unverified outputs are replaced by the measured run.

Twenty cases are split into 14 training, 2 validation, and 4 held-out cases in `finetune/examples.json`. Splits are fixed before training. Training uses original demonstration paragraphs based on source summaries, not quotations or article bodies; validation cases never receive gradient updates. All twenty outputs are shown for inspection, but only the four held-out cases inform the improvement gate. Four cases are insufficient to establish production generalization. A real pilot needs a larger licensed corpus and independent blinded human review.

The golden record is a citation card, not a reference blog post. Its word count is used for the requested concision proxy, so length scores depend on that artifact format. Targets are a small set of authored demonstrations, not examples approved by Fly.io. This limitation is explicit rather than hidden by an impressive score.

## Layout

- `eval/rubric.yaml`: four weighted criteria and descriptive levels.
- `eval/golden_set.jsonl`: 20 citation cards; each line is its own JSON object.
- `eval/fly_raw/`: title, URL, original summary, short excerpt, and source-matched terminology; no full articles.
- `eval/verify_sources.py`: HTTP, excerpt, terminology, uniqueness, and format checks.
- `eval/generate_outputs.py`: sequential local generation and provenance.
- `eval/score_heuristic.py`: deterministic scoring, exact ID matching, empty-output rejection.
- `eval/score_mlx.py`: optional local 7B judge; strict JSON scores; one model resident.
- `eval/report.py`: measured comparison, held-out decision gate, and resource data.
- `finetune/examples.json`: original training/validation targets and held-out prompts.
- `finetune/train_lora.py`: response-masked training, accumulation, validation, checkpoints.
- `finetune/config.yaml`: training settings.
- `finetune/output/`: generated adapters, training metrics, and optional exports (not committed).
- `serve/`: optional Ollama and Linux vLLM configs.
- `tests/`: evaluator guards, adapter-fusion export, resumable downloads, and checksum rejection checks.

## Rubric and limits

| Criterion | Weight | Signal |
|---|---:|---|
| Concision | 30% | Word count relative to citation card; very short outputs penalized |
| Product opinion | 25% | Unique opinion markers, so repetition does not increase the count |
| Technical specificity | 25% | Source terminology and technical patterns with word boundaries |
| Anti-fluff | 20% | Specified marketing phrases |

A weighted score of 3.5 passes an individual case. Scores are proxies, not semantic judgments: keyword stuffing, irrelevant technical details, and confidently wrong claims can still score well. The historical Fly.io corpus itself includes marketing language and long posts. The rubric describes the desired writing contract, not a validated universal definition of Fly.io's voice. Do not tune thresholds to force a baseline of 2.9 or a positive result.

A held-out gain over 0.15 supports further review, not automatic deployment. The report always requires human factuality, brand, and safety review before production. It makes no unmeasured 10× token or cost claim.

## Sources and excerpts

Each citation card links to its source; each source JSON stores at most 25 quoted words (currently shorter). Summaries are original. Short quotation is a project constraint, not a blanket legal guarantee. Source content and Fly.io trademarks remain their owners' property. All twenty sources are distinct Fly.io blog URLs. These are historical publications, not current product specifications or promises of availability. Source notes prevent invented current prices or compliance guarantees. Excerpts were selected from article bodies, not subscription banners. The repository does not distribute scraped full articles.

The original topic labels included unsupported claims. Prompts now follow verified articles, covering Machines, packet processing, Docker, GPUs, Postgres, WireGuard, regions, pricing, migration, deployment, event scaling, FLAME, SOC2, secrets, CLI, Sprites, product retrospectives, logging, serverless architecture, and Kubernetes. CI/CD and multi-cloud are represented through CLI deployment and external-network peering, rather than dedicated customer case studies.

Validate JSONL line by line (a whole JSONL file is not one JSON document):

```bash
.venv/bin/python eval/verify_sources.py
.venv/bin/python -c 'import json; [json.loads(x) for x in open("eval/golden_set.jsonl") if x.strip()]'
.venv/bin/python -m unittest discover -s tests
```

## Training

Qwen2.5-7B-Instruct 4-bit, sequence limit 1024, microbatch 1, gradient accumulation 8, three epochs. The last 16 transformer blocks receive rank-16 adapters on q/k/v/o projections. `alpha=32` is converted to MLX's multiplier `scale=alpha/rank=2`. Model-native chat formatting is used consistently for training and generation. Prompt tokens are masked out of the loss, and no padded tokens contribute. Incomplete accumulation groups are averaged by their actual count and applied at each epoch boundary. Gradients and optimizer state are evaluated eagerly to avoid retaining computation graphs. Gradient checkpointing reduces activation memory.

The AdamW optimizer uses configured weight decay and warmup counted in optimizer updates. The fixed seed governs shuffling, dropout, and generation. Validation loss and per-epoch adapters are saved. The full flattened set of trainable adapter tensors is exported; no incorrect assumption about the first sixteen layers is used. The run reloads the final adapter for evaluation. It does not choose checkpoints based on held-out performance.

## Serving and optional GGUF export

The primary completed local path is MLX, which needs no GGUF conversion:

```bash
.venv/bin/python -m mlx_lm generate \
  --model mlx-community/Qwen2.5-7B-Instruct-4bit \
  --adapter-path finetune/output/lora-flyio-qwen25-7b \
  --max-tokens 256 --prompt 'Explain why idle VMs should stop.'
```

For GGUF, Qwen export goes through a fused HF-format model and llama.cpp. `mlx_lm.convert --quantize q4_k_m` does not produce GGUF, and vLLM cannot directly consume MLX adapters as PEFT adapters. The provided vLLM config therefore serves the fused GGUF without a second adapter.

```bash
mkdir -p .third_party
git clone --depth 1 https://github.com/ggml-org/llama.cpp .third_party/llama.cpp
git -C .third_party/llama.cpp checkout "$(cat finetune/llama_cpp_revision.txt)"
cmake -S .third_party/llama.cpp -B .third_party/llama.cpp/build -DGGML_METAL=ON -DLLAMA_CURL=OFF
cmake --build .third_party/llama.cpp/build --target llama-quantize -j 4
.venv/bin/python -m pip install -r requirements-export.txt
bash finetune/quantize.sh
ollama create flyio-qwen25-7b -f serve/ollama_modelfile
ollama run flyio-qwen25-7b
```

The export script keeps the base in 4-bit memory and writes one fused FP16 module at a time into HF shards. This avoids holding the whole FP16 model in RAM. Intermediate files still require roughly 30 GB of disk, plus the final Q4_K_M model. Export remains optional (`EXPORT_GGUF=1 ./run_demo.sh`). `vllm serve --config serve/vllm_config.yaml` requires a separate compatible Linux CUDA installation; the runner never provisions or pays for a host. See `demo/run_status.json` for what was actually executed.

## Two-week pilot scope

$4,000 is a proposed service fee, not a promised revenue outcome. Days 1–3: agree acceptance criteria, license original training examples, and define the held-out set. Days 4–5: measure prompted baseline and review failures. Days 6–8: adapt locally and compare with a stronger prompting baseline. Days 9–10: blinded human review, report, deployment configuration, and rollback handoff. Deliver a no-deploy recommendation when warranted. Excludes production hosting, extensive data labeling, ongoing monitoring, and guaranteed commercial uplift.

To extend to another voice, replace source cards and original training examples, redesign the rubric with the client, freeze held-out cases before training, and repeat the run. Never train on the client's evaluation answers.

Implementation references: [MLX LoRA documentation](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md), [MLX fuse implementation](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/fuse.py), and [llama.cpp](https://github.com/ggml-org/llama.cpp).
