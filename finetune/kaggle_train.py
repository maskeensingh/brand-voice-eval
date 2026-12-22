"""Standalone CUDA/PEFT QLoRA fallback script for Kaggle T4/P100/A100 GPUs.

Only needed when training scales beyond local Apple Silicon (e.g. >500 examples
or larger 14B-32B base models). Not executed locally.

Usage on Kaggle (after uploading brands/<slug>/dataset/examples.jsonl):
  pip install "torch>=2.3" "transformers>=4.46" "peft>=0.13" "bitsandbytes>=0.44" "accelerate>=1.0"
  python kaggle_train.py --dataset /kaggle/input/meridian-cloud/examples.jsonl --output /kaggle/working/lora-meridian-cuda
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    p.add_argument("--dataset", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--epochs", type=int, default=3)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--lora-rank", type=int, default=16)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--resume", default=None)
    args = p.parse_args()

    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from torch.utils.data import Dataset
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        Trainer,
        TrainingArguments,
    )

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    ds_path = Path(args.dataset)
    rows = [json.loads(line) for line in ds_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    train_rows = [r for r in rows if r["split"] == "train"]
    val_rows = [r for r in rows if r["split"] == "validation"]
    assert train_rows and val_rows, "Dataset must contain train and validation splits."

    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    def format_prompt(row: dict) -> str:
        bullets = "\n".join(f"- {f}" for f in row["facts"])
        return (
            f"{row['task'].strip()}\n\n"
            "Use only the supplied facts below. Do not invent numbers, benchmarks, prices, "
            "dates, compliance claims, or product features that are not in the facts.\n\n"
            f"Supplied facts:\n{bullets}"
        )

    class MaskedSFTDataset(Dataset):
        def __init__(self, items: list[dict], max_len: int = 1024) -> None:
            self.encoded = []
            for r in items:
                msgs = [{"role": "user", "content": format_prompt(r)}]
                prefix = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True)
                full = tok.apply_chat_template(
                    msgs + [{"role": "assistant", "content": r["reference_response"]}],
                    tokenize=True,
                )
                if len(full) > max_len:
                    raise ValueError(f"{r['id']} exceeds max_len={max_len}")
                labels = [-100] * len(prefix) + full[len(prefix) :]
                self.encoded.append((full, labels))

        def __len__(self) -> int:
            return len(self.encoded)

        def __getitem__(self, idx: int) -> dict:
            ids, labels = self.encoded[idx]
            return {
                "input_ids": torch.tensor(ids, dtype=torch.long),
                "labels": torch.tensor(labels, dtype=torch.long),
                "attention_mask": torch.ones(len(ids), dtype=torch.long),
            }

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
    )
    model = AutoModelForCausalLM.from_pretrained(args.model, quantization_config=bnb, device_map="auto")
    model = prepare_model_for_kbit_training(model)
    peft_cfg = LoraConfig(
        r=args.lora_rank,
        lora_alpha=args.lora_rank * 2,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, peft_cfg)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    training_args = TrainingArguments(
        output_dir=str(out_dir),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=args.lr,
        weight_decay=0.01,
        warmup_steps=3,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        seed=args.seed,
        fp16=not torch.cuda.is_bf16_supported(),
        bf16=torch.cuda.is_bf16_supported(),
        report_to=[],
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=MaskedSFTDataset(train_rows),
        eval_dataset=MaskedSFTDataset(val_rows),
    )
    trainer.train(resume_from_checkpoint=args.resume)
    model.save_pretrained(str(out_dir / "best_adapter"))
    meta = {
        "model": args.model,
        "dataset_sha256": hashlib.sha256(ds_path.read_bytes()).hexdigest(),
        "epochs": args.epochs,
        "lr": args.lr,
        "lora_rank": args.lora_rank,
        "seed": args.seed,
        "train_count": len(train_rows),
        "val_count": len(val_rows),
    }
    (out_dir / "run_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print("Saved best PEFT adapter to", out_dir / "best_adapter")


if __name__ == "__main__":
    main()
