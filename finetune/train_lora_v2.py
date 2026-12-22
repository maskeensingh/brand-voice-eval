"""Clean, leakage-gated MLX QLoRA trainer with validation-only checkpoint selection.

Refuses to train if dataset schema, provenance, quality, or leakage checks fail.
Never touches held-out examples during training or checkpoint selection.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import shutil
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from voiceqa.config import load_brand
from voiceqa.dataset import format_task_prompt, load_jsonl, validate_dataset


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="finetune/config_v2.yaml")
    p.add_argument("--dry-run", action="store_true", help="Validate data/config without training.")
    a = p.parse_args()

    cfg = yaml.safe_load((ROOT / a.config).read_text(encoding="utf-8"))
    brand = load_brand(cfg["brand"])
    dataset_path = ROOT / cfg["data"]["dataset_path"]

    # Hard leakage & quality gate before touching GPU memory
    report = validate_dataset(
        dataset_path,
        allowed_terms=brand.config.approved_terms,
        prohibited_terms=brand.config.prohibited_terms,
        use_semantic=False,
    )
    if not report["passed"]:
        print(json.dumps(report, indent=2), file=sys.stderr)
        raise SystemExit("ABORTED: Dataset failed schema/quality/leakage gate.")

    examples = load_jsonl(dataset_path)
    train_rows = [e for e in examples if e["split"] == "train"]
    val_rows = [e for e in examples if e["split"] == "validation"]
    heldout_ids = [e["id"] for e in examples if e["split"] == "heldout"]
    print(
        f"Dataset gate PASSED: {len(train_rows)} train, {len(val_rows)} val, "
        f"{len(heldout_ids)} heldout (heldout untouched). "
        f"mean_prompt_target_4gram={report['leakage']['stats']['mean_prompt_target_4gram']}",
        flush=True,
    )
    if a.dry_run:
        return

    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    import mlx.core as mx
    import mlx.nn as nn
    import mlx.optimizers as optim
    from mlx.utils import tree_flatten, tree_map
    from mlx_lm import load
    from mlx_lm.tuner import linear_to_lora_layers
    from mlx_lm.tuner.trainer import grad_checkpoint

    t = cfg["training"]
    random.seed(t["seed"])
    mx.random.seed(t["seed"])
    assert t["batch_size"] == 1 and t["max_seq_length"] <= 1024

    out = ROOT / cfg["output"]["dir"]
    out.mkdir(parents=True, exist_ok=True)

    model_path = cfg["model"]["path"]
    revision = cfg["model"].get("revision")
    model, tok = load(model_path, revision=revision)
    if not any(
        isinstance(m, nn.QuantizedLinear) and m.bits == 4
        for _, m in model.named_modules()
    ):
        raise ValueError("Expected a 4-bit quantized base model.")
    model.freeze()

    lp = {
        "rank": cfg["lora"]["rank"],
        "scale": cfg["lora"]["alpha"] / cfg["lora"]["rank"],
        "dropout": cfg["lora"]["dropout"],
        "keys": ["self_attn." + x + "_proj" for x in ("q", "k", "v", "o")],
    }
    linear_to_lora_layers(model, cfg["lora"]["layers"], lp)
    grad_checkpoint(model.layers[0])

    adapter_cfg = {
        "model": model_path,
        "revision": revision,
        "fine_tune_type": "lora",
        "num_layers": cfg["lora"]["layers"],
        "lora_parameters": lp,
    }
    (out / "adapter_config.json").write_text(
        json.dumps(adapter_cfg, indent=2) + "\n", encoding="utf-8"
    )

    def encode(row: dict) -> tuple:
        user_prompt = format_task_prompt(row["task"], row["facts"])
        msgs = [{"role": "user", "content": user_prompt}]
        prefix = tok.apply_chat_template(
            msgs, tokenize=True, add_generation_prompt=True, return_dict=False
        )
        full = tok.apply_chat_template(
            msgs + [{"role": "assistant", "content": row["reference_response"]}],
            tokenize=True,
            return_dict=False,
        )
        if full[: len(prefix)] != prefix:
            raise ValueError(f"Chat template prefix mismatch for {row['id']}")
        if len(full) > t["max_seq_length"]:
            raise ValueError(f"Example {row['id']} exceeds max_seq_length={t['max_seq_length']}")
        return (
            mx.array(full[:-1])[None, :],
            mx.array(full[1:])[None, :],
            mx.array([int(i >= len(prefix) - 1) for i in range(len(full) - 1)])[None, :],
        )

    train_data = [encode(r) for r in train_rows]
    val_data = [encode(r) for r in val_rows]

    def loss_fn(m, x, y, mask):
        losses = nn.losses.cross_entropy(m(x), y, reduction="none")
        return (losses * mask).sum() / mx.maximum(mask.sum(), 1.0)

    opt = optim.AdamW(
        learning_rate=float(t["learning_rate"]),
        weight_decay=float(t["weight_decay"]),
    )
    vg = nn.value_and_grad(model, loss_fn)

    # Evaluate zero-epoch (untrained base) validation loss as sanity anchor
    model.eval()
    base_val_losses = [float(loss_fn(model, *b)) for b in val_data]
    base_val_loss = sum(base_val_losses) / len(base_val_losses)
    print(f"epoch=0 (base) validation_loss={base_val_loss:.4f}", flush=True)

    metrics: dict = {
        "brand": cfg["brand"],
        "brand_version": brand.config.version,
        "model": model_path,
        "revision": revision,
        "config_path": a.config,
        "config_sha256": hashlib.sha256((ROOT / a.config).read_bytes()).hexdigest(),
        "dataset_sha256": report["dataset_sha256"],
        "leakage_passed": report["leakage"]["passed"],
        "mean_prompt_target_4gram": report["leakage"]["stats"]["mean_prompt_target_4gram"],
        "seed": t["seed"],
        "lora": cfg["lora"],
        "training": t,
        "train_ids": [r["id"] for r in train_rows],
        "validation_ids": [r["id"] for r in val_rows],
        "heldout_ids_untouched": heldout_ids,
        "base_validation_loss": round(base_val_loss, 6),
        "max_train_sequence_tokens": max(int(b[0].shape[1]) + 1 for b in train_data),
        "max_validation_sequence_tokens": max(int(b[0].shape[1]) + 1 for b in val_data),
        "epochs": [],
    }

    best_val = float("inf")
    best_epoch = None
    updates = 0
    start = time.monotonic()

    for epoch in range(1, t["num_epochs"] + 1):
        model.train()
        random.shuffle(train_data)
        losses: list[float] = []
        acc = None
        n = 0
        for i, batch in enumerate(train_data):
            loss, g = vg(model, *batch)
            mx.eval(loss, g)
            losses.append(float(loss))
            acc = g if acc is None else tree_map(lambda x, y: x + y, acc, g)
            n += 1
            mx.eval(acc)
            if n == t["gradient_accumulation_steps"] or i == len(train_data) - 1:
                updates += 1
                lr_scale = min(1.0, updates / max(t["warmup_steps"], 1))
                opt.learning_rate = float(t["learning_rate"]) * lr_scale
                opt.update(model, tree_map(lambda x: x / n, acc))
                mx.eval(model.parameters(), opt.state)
                acc = None
                n = 0
            mx.clear_cache()

        model.eval()
        val_losses = [float(loss_fn(model, *b)) for b in val_data]
        val_loss = sum(val_losses) / len(val_losses)
        train_loss = sum(losses) / len(losses)

        state = dict(tree_flatten(model.trainable_parameters()))
        assert state and all("lora_" in k for k in state), "Unexpected trainable keys"
        for k, tensor in state.items():
            if not bool(mx.all(mx.isfinite(tensor)).item()):
                raise RuntimeError(f"Non-finite value in adapter tensor: {k}")

        ep_path = out / f"epoch-{epoch}.safetensors"
        mx.save_safetensors(str(ep_path), state)

        if val_loss < best_val:
            best_val = val_loss
            best_epoch = epoch
            shutil.copy2(ep_path, out / "adapters.safetensors")

        ep_info = {
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "validation_loss": round(val_loss, 6),
            "checkpoint": ep_path.name,
        }
        metrics["epochs"].append(ep_info)
        metrics["selected_epoch"] = best_epoch
        metrics["selected_validation_loss"] = round(best_val, 6)
        metrics["seconds"] = round(time.monotonic() - start, 3)
        metrics["peak_memory_gb"] = round(mx.get_peak_memory() / 1e9, 4)
        metrics["optimizer_updates"] = updates
        metrics["adapter_tensors"] = len(state)
        metrics["adapter_sha256"] = hashlib.sha256(
            (out / "adapters.safetensors").read_bytes()
        ).hexdigest()

        (out / "training_metrics.json").write_text(
            json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
        )
        print(
            f"epoch={epoch}/{t['num_epochs']} train_loss={train_loss:.4f} "
            f"val_loss={val_loss:.4f} best_epoch={best_epoch} "
            f"mem={metrics['peak_memory_gb']:.2f}GB",
            flush=True,
        )

    print(
        f"Training complete in {metrics['seconds']:.1f}s. "
        f"Selected epoch={best_epoch} (val_loss={best_val:.4f}, base_val={base_val_loss:.4f}).",
        flush=True,
    )


if __name__ == "__main__":
    main()
