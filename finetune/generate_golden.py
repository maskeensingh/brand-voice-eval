#!/usr/bin/env python3
"""Generate outputs from model for golden set evaluation."""

import json
import yaml
from pathlib import Path
import mlx.core as mx
from mlx_lm import load
from mlx_lm.generate import stream_generate
from mlx_lm.sample_utils import make_sampler
from mlx_lm.tuner import linear_to_lora_layers

ROOT = Path(__file__).resolve().parents[1]


def main():
    # Load config
    config_path = ROOT / "finetune/config.yaml"
    c = yaml.safe_load(config_path.read_text())
    
    # Check if we should use LoRA
    import sys
    use_lora = "--lora" in sys.argv
    
    # Load model
    model, tok = load(c["model"]["path"], revision=c["model"].get("revision"))
    
    if use_lora:
        # Apply LoRA
        model.freeze()
        lp = {
            "rank": c["lora"]["rank"],
            "scale": c["lora"]["alpha"] / c["lora"]["rank"],
            "dropout": c["lora"]["dropout"],
            "keys": ["self_attn." + x + "_proj" for x in ["q", "k", "v", "o"]],
        }
        linear_to_lora_layers(model, c["lora"]["layers"], lp)
        
        # Load adapters
        adapter_path = ROOT / c["output"]["dir"] / "adapters.safetensors"
        model.load_weights(str(adapter_path), strict=False)
        model.eval()
        suffix = "tuned"
    else:
        model.eval()
        suffix = "baseline"
    
    # Load golden set
    with open(ROOT / "eval/golden_set.jsonl") as f:
        golden = [json.loads(l) for l in f]
    
    # Create sampler
    sampler = make_sampler(temp=0.7, top_p=0.95)
    
    print(f"Generating {suffix.upper()} outputs for {len(golden)} golden set examples...")
    
    outputs = {}
    for i, ex in enumerate(golden):
        print(f"  [{i+1}/{len(golden)}] {ex['id']}")
        
        prompt_text = ex["input"]
        
        # Generate
        response_text = ""
        for resp in stream_generate(
            model,
            tok,
            prompt_text,
            max_tokens=256,
            sampler=sampler,
        ):
            response_text += resp.text
        
        outputs[ex["id"]] = response_text.strip()
    
    # Save outputs
    output_dir = ROOT / "eval" / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{suffix}_golden.json"
    with open(output_file, "w") as f:
        json.dump(outputs, f, indent=2)
    
    print(f"\nSaved outputs to {output_file}")


if __name__ == "__main__":
    main()