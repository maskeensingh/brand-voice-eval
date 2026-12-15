#!/usr/bin/env python3
"""Generate outputs from BASE model (no LoRA) for evaluation."""

import json
import yaml
from pathlib import Path
import mlx.core as mx
from mlx_lm import load
from mlx_lm.generate import stream_generate
from mlx_lm.sample_utils import make_sampler

ROOT = Path(__file__).resolve().parents[1]


def main():
    # Load config
    config_path = ROOT / "finetune/config.yaml"
    c = yaml.safe_load(config_path.read_text())
    
    # Load model (base, no LoRA)
    model, tok = load(c["model"]["path"], revision=c["model"].get("revision"))
    model.eval()
    
    # Load examples
    examples = json.loads((ROOT / c["data"]["examples_path"]).read_text())
    heldout = [d for d in examples if d["split"] == "heldout"]
    
    # Create sampler with temperature
    sampler = make_sampler(temp=0.7, top_p=0.95)
    
    print(f"Generating BASELINE outputs for {len(heldout)} held-out examples...")
    
    outputs = []
    for i, ex in enumerate(heldout):
        print(f"  [{i+1}/{len(heldout)}] {ex['id']}")
        
        msgs = [{"role": "user", "content": ex["prompt"]}]
        prompt_text = tok.apply_chat_template(
            msgs, tokenize=False, add_generation_prompt=True
        )
        
        # Generate using stream_generate
        response_text = ""
        for resp in stream_generate(
            model,
            tok,
            prompt_text,
            max_tokens=256,
            sampler=sampler,
        ):
            response_text += resp.text
        
        outputs.append({
            "id": ex["id"],
            "prompt": ex["prompt"],
            "reference": ex["response"],
            "generated": response_text.strip(),
            "split": "heldout"
        })
    
    # Save outputs
    output_dir = ROOT / "eval" / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "baseline_heldout.jsonl"
    with open(output_file, "w") as f:
        for o in outputs:
            f.write(json.dumps(o) + "\n")
    
    print(f"\nSaved outputs to {output_file}")


if __name__ == "__main__":
    main()