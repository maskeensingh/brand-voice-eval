"""Small, response-masked QLoRA run with disjoint evaluation cases."""

import argparse, json, random, time
from pathlib import Path
import yaml
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_map, tree_flatten
from mlx_lm import load
from mlx_lm.tuner import linear_to_lora_layers
from mlx_lm.tuner.trainer import grad_checkpoint

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="finetune/config.yaml")
    a = p.parse_args()
    c = yaml.safe_load(Path(a.config).read_text())
    t = c["training"]
    random.seed(t["seed"])
    mx.random.seed(t["seed"])
    assert t["batch_size"] == 1 and t["max_seq_length"] <= 1024
    out = ROOT / c["output"]["dir"]
    out.mkdir(parents=True, exist_ok=True)
    model, tok = load(c["model"]["path"], revision=c["model"].get("revision"))
    if not any(
        isinstance(m, nn.QuantizedLinear) and m.bits == 4
        for _, m in model.named_modules()
    ):
        raise ValueError("Expected a 4-bit quantized base")
    model.freeze()
    lp = {
        "rank": c["lora"]["rank"],
        "scale": c["lora"]["alpha"] / c["lora"]["rank"],
        "dropout": c["lora"]["dropout"],
        "keys": ["self_attn." + x + "_proj" for x in ["q", "k", "v", "o"]],
    }
    linear_to_lora_layers(model, c["lora"]["layers"], lp)
    grad_checkpoint(model.layers[0])
    config = {
        "model": c["model"]["path"],
        "fine_tune_type": "lora",
        "num_layers": c["lora"]["layers"],
        "lora_parameters": lp,
    }
    (out / "adapter_config.json").write_text(json.dumps(config, indent=2))
    examples = json.loads((ROOT / c["data"]["examples_path"]).read_text())

    def encode(d):
        msgs = [{"role": "user", "content": d["prompt"]}]
        prefix = tok.apply_chat_template(
            msgs, tokenize=True, add_generation_prompt=True, return_dict=False
        )
        full = tok.apply_chat_template(
            msgs + [{"role": "assistant", "content": d["response"]}],
            tokenize=True,
            return_dict=False,
        )
        if full[: len(prefix)] != prefix:
            raise ValueError("Chat template prefix mismatch")
        if len(full) > t["max_seq_length"]:
            raise ValueError("Training example exceeds 1024 tokens")
        return (
            mx.array(full[:-1])[None, :],
            mx.array(full[1:])[None, :],
            mx.array([int(i >= len(prefix) - 1) for i in range(len(full) - 1)])[
                None, :
            ],
        )

    ids = [d["id"] for d in examples]
    if len(ids) != len(set(ids)) or any(
        d["split"] not in {"train", "validation", "heldout"} for d in examples
    ):
        raise ValueError("Invalid or overlapping example IDs/splits")
    train = [encode(d) for d in examples if d["split"] == "train"]
    valid = [encode(d) for d in examples if d["split"] == "validation"]

    def loss_fn(m, x, y, mask):
        losses = nn.losses.cross_entropy(m(x), y, reduction="none")
        return (losses * mask).sum() / mask.sum()

    opt = optim.AdamW(
        learning_rate=float(t["learning_rate"]), weight_decay=t["weight_decay"]
    )
    vg = nn.value_and_grad(model, loss_fn)
    metrics = {
        "model": c["model"]["path"],
        "train_ids": [d["id"] for d in examples if d["split"] == "train"],
        "validation_ids": [d["id"] for d in examples if d["split"] == "validation"],
        "heldout_ids": [d["id"] for d in examples if d["split"] == "heldout"],
        "epochs": [],
        "max_train_sequence_tokens": max(int(b[0].shape[1]) + 1 for b in train),
        "max_validation_sequence_tokens": max(int(b[0].shape[1]) + 1 for b in valid),
    }
    start = time.monotonic()
    updates = 0
    for epoch in range(t["num_epochs"]):
        model.train()
        random.shuffle(train)
        losses = []
        acc = None
        n = 0
        for i, b in enumerate(train):
            loss, g = vg(model, *b)
            mx.eval(loss, g)
            losses.append(float(loss))
            acc = g if acc is None else tree_map(lambda x, y: x + y, acc, g)
            n += 1
            mx.eval(acc)
            if n == t["gradient_accumulation_steps"] or i == len(train) - 1:
                updates += 1
                opt.learning_rate = float(t["learning_rate"]) * min(
                    1, updates / max(t["warmup_steps"], 1)
                )
                opt.update(model, tree_map(lambda x: x / n, acc))
                mx.eval(model.parameters(), opt.state)
                acc = None
                n = 0
            mx.clear_cache()
            print(
                f"epoch={epoch+1} sample={i+1}/{len(train)} loss={float(loss):.4f}",
                flush=True,
            )
        model.eval()
        vl = [float(loss_fn(model, *b)) for b in valid]
        state = dict(tree_flatten(model.trainable_parameters()))
        assert state and all("lora_" in k for k in state)
        mx.save_safetensors(str(out / "adapters.safetensors"), state)
        mx.save_safetensors(str(out / f"epoch-{epoch+1}.safetensors"), state)
        metrics["epochs"].append(
            {
                "epoch": epoch + 1,
                "train_loss": sum(losses) / len(losses),
                "validation_loss": sum(vl) / len(vl),
            }
        )
        metrics.update(
            seconds=time.monotonic() - start,
            peak_memory_gb=mx.get_peak_memory() / 1e9,
            optimizer_updates=updates,
            adapter_tensors=len(state),
        )
        (out / "training_metrics.json").write_text(json.dumps(metrics, indent=2))
        (ROOT / "demo").mkdir(exist_ok=True)
        (ROOT / "demo/training_metrics.json").write_text(json.dumps(metrics, indent=2))
        print(metrics["epochs"][-1], flush=True)


if __name__ == "__main__":
    main()
