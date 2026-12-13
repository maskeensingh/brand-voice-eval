"""Export fused HF shards while keeping only one dequantized module in memory."""

import argparse
import json
from pathlib import Path
import mlx.core as mx
import mlx.nn as nn
from mlx_lm import load
from mlx_lm.tuner.lora import LoRALinear


def export_modules(model, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    weight_map = {}
    total_size = 0
    consumed = []
    for name, module in model.named_modules():
        if any(name.startswith(prefix + ".") for prefix in consumed):
            continue
        if isinstance(module, LoRALinear):
            values = module.fuse(dequantize=True).parameters()
            consumed.append(name)
        elif isinstance(module, (nn.QuantizedLinear, nn.QuantizedEmbedding)):
            values = {
                "weight": mx.dequantize(
                    module.weight,
                    module.scales,
                    module.biases,
                    group_size=module.group_size,
                    bits=module.bits,
                    mode=module.mode,
                )
            }
            if "bias" in module:
                values["bias"] = module.bias
            consumed.append(name)
        else:
            values = {
                k: v for k, v in module.parameters().items() if isinstance(v, mx.array)
            }
        arrays = {
            f"{name}.{key}" if name else key: value.astype(mx.float16)
            for key, value in values.items()
            if isinstance(value, mx.array)
        }
        if not arrays:
            continue
        mx.eval(arrays)
        filename = f"model-{len(set(weight_map.values()))+1:05d}.safetensors"
        mx.save_safetensors(str(output / filename), arrays, metadata={"format": "pt"})
        for key, value in arrays.items():
            if key in weight_map:
                raise ValueError(f"Duplicate tensor: {key}")
            weight_map[key] = filename
            total_size += value.nbytes
        del arrays, values
        mx.clear_cache()
    if not weight_map or any("lora_" in k or ".linear." in k for k in weight_map):
        raise ValueError("Incomplete adapter fusion")
    (output / "model.safetensors.index.json").write_text(
        json.dumps(
            {"metadata": {"total_size": total_size}, "weight_map": weight_map}, indent=2
        )
    )
    return weight_map


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--adapter", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    model, tokenizer, config = load(
        "mlx-community/Qwen2.5-7B-Instruct-4bit",
        revision="c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed",
        adapter_path=a.adapter,
        return_config=True,
    )
    out = Path(a.output)
    weights = export_modules(model, out)
    config.pop("quantization", None)
    config.pop("quantization_config", None)
    config["torch_dtype"] = "float16"
    (out / "config.json").write_text(json.dumps(config, indent=2))
    tokenizer.save_pretrained(out)
    print(
        f"Exported {len(weights)} fused tensors; peak MLX memory {mx.get_peak_memory()/1e9:.2f} GB",
        flush=True,
    )


if __name__ == "__main__":
    main()
