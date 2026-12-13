#!/usr/bin/env python3
"""
MLX LoRA Fine-Tuning for Apple Silicon (M3 Pro 18GB)
Optimized for 7B models with 4-bit quantization.
"""

import argparse
import json
import yaml
from pathlib import Path
import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx_lm import load, generate
from mlx_lm.tuner import train, linear_to_lora_layers
from mlx_lm.utils import load_config
import numpy as np
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

console = Console()

def load_training_data(data_path: Path, tokenizer, max_seq_length: int = 1024):
    """Load JSONL training data and tokenize. Returns list of (input_ids, labels) tuples."""
    texts = []
    with open(data_path) as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                # Format as instruction-following: prompt + response
                text = f"### Instruction:\n{d['input']}\n\n### Response:\n{d['expected_output']}"
                texts.append(text)
    
    console.print(f"[green]Loaded {len(texts)} training examples[/green]")
    
    # Tokenize - return (input_ids, labels) tuples for training
    tokenized = []
    for text in texts:
        tokens = tokenizer.encode(text)
        if len(tokens) > max_seq_length:
            tokens = tokens[:max_seq_length]
        # For causal LM, labels are the same as input_ids (shifted by 1 in loss)
        tokenized.append((mx.array(tokens[:-1]), mx.array(tokens[1:])))
    
    return tokenized

def create_lora_model(model, config):
    """Apply LoRA adapters to model using mlx_lm.tuner API."""
    from mlx_lm.tuner import linear_to_lora_layers
    
    lora_layers = config.get("layers", 16)
    lora_rank = config.get("rank", 16)
    lora_alpha = config.get("alpha", 32)
    lora_dropout = config.get("dropout", 0.05)
    
    # Freeze base model
    model.freeze()
    
    # Apply LoRA to attention layers - config dict format
    lora_config = {
        "rank": lora_rank,
        "scale": lora_alpha,
        "dropout": lora_dropout,
        # Target q_proj, k_proj, v_proj, o_proj in attention
    }
    
    linear_to_lora_layers(
        model,
        lora_layers,
        lora_config
    )
    
    console.print(f"[green]Applied LoRA to {lora_layers} layers (rank={lora_rank}, alpha={lora_alpha})[/green]")
    return model

def train(config_path: Path):
    with open(config_path) as f:
        config = yaml.safe_load(f)
    
    model_path = config["model"]["path"]
    data_path = Path(config["data"]["train_path"])
    output_dir = Path(config["output"]["dir"])
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Training hyperparams
    max_seq_length = config["training"].get("max_seq_length", 1024)
    batch_size = config["training"].get("batch_size", 1)
    learning_rate = config["training"].get("learning_rate", 2e-4)
    num_epochs = config["training"].get("num_epochs", 3)
    gradient_accumulation = config["training"].get("gradient_accumulation_steps", 8)
    lora_rank = config["lora"].get("rank", 16)
    lora_alpha = config["lora"].get("alpha", 32)
    lora_dropout = config["lora"].get("dropout", 0.05)
    lora_layers = config["lora"].get("layers", 16)
    
    console.print(f"[bold]Loading model: {model_path}[/bold]")
    model, tokenizer = load(model_path)
    
    console.print("[bold]Applying LoRA adapters...[/bold]")
    model = create_lora_model(model, config["lora"])
    
    console.print(f"[bold]Loading training data: {data_path}[/bold]")
    train_data = load_training_data(data_path, tokenizer, max_seq_length)
    
    # Count trainable params - iterate through model state
    def get_trainable_params(model):
        params = []
        def recurse(obj, prefix=""):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    recurse(v, f"{prefix}.{k}" if prefix else k)
            elif hasattr(obj, 'requires_grad') and obj.requires_grad:
                params.append((prefix, obj))
        recurse(model.parameters())
        return params
    
    trainable_params = get_trainable_params(model)
    console.print(f"[green]Trainable parameters: {sum(p.size for _, p in trainable_params) / 1e6:.1f}M[/green]")
    
    # Custom training loop using nn.value_and_grad
    import mlx.optimizers as optim
    from mlx_lm.tuner.trainer import tree_map
    optimizer = optim.AdamW(learning_rate=learning_rate)
    
    # Create loss function for value_and_grad
    def loss_fn(model, inputs, labels):
        logits = model(inputs)
        loss = nn.losses.cross_entropy(
            logits.reshape(-1, logits.shape[-1]),
            labels.reshape(-1),
            reduction="mean"
        )
        return loss
    
    value_and_grad_fn = nn.value_and_grad(model, loss_fn)
    
    console.print(f"[bold]Training: {num_epochs} epochs, batch_size={batch_size}, grad_accum={gradient_accumulation}[/bold]")
    
    model.train()
    step = 0
    accumulated_loss = 0
    accumulated_grads = None
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=console
    ) as progress:
        epoch_task = progress.add_task("Epochs", total=num_epochs)
        
        for epoch in range(num_epochs):
            progress.update(epoch_task, description=f"Epoch {epoch+1}/{num_epochs}")
            epoch_loss = 0
            num_batches = 0
            
            # Shuffle
            indices = np.random.permutation(len(train_data))
            
            batch_task = progress.add_task("Batches", total=len(train_data)//batch_size)
            
            for i in range(0, len(train_data), batch_size):
                batch_indices = indices[i:i+batch_size]
                batch = [train_data[idx] for idx in batch_indices]
                
                # Pad batch to same length
                max_len = max(len(inp) for inp, _ in batch)
                padded_inputs = []
                padded_labels = []
                for inp, lbl in batch:
                    pad_len = max_len - len(inp)
                    if pad_len > 0:
                        pad_val = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else tokenizer.eos_token_id
                        inp = mx.concatenate([inp, mx.array([pad_val] * pad_len)])
                        lbl = mx.concatenate([lbl, mx.array([-100] * pad_len)])  # -100 ignored in loss
                    padded_inputs.append(inp)
                    padded_labels.append(lbl)
                
                batch_input = mx.stack(padded_inputs)
                batch_labels = mx.stack(padded_labels)
                
                # Forward + backward using value_and_grad
                loss, grads = value_and_grad_fn(model, batch_input, batch_labels)
                
                # Accumulate gradients using tree_map
                if accumulated_grads is None:
                    accumulated_grads = grads
                else:
                    accumulated_grads = tree_map(lambda x, y: x + y, accumulated_grads, grads)
                
                accumulated_loss += loss.item()
                step += 1
                
                if step % gradient_accumulation == 0:
                    # Average accumulated gradients
                    if gradient_accumulation > 1:
                        accumulated_grads = tree_map(lambda x: x / gradient_accumulation, accumulated_grads)
                    
                    # Update model
                    optimizer.update(model, accumulated_grads)
                    accumulated_grads = None
                    
                    progress.update(batch_task, advance=1)
                    epoch_loss += accumulated_loss / gradient_accumulation
                    accumulated_loss = 0
                    num_batches += 1
            
            avg_loss = epoch_loss / max(num_batches, 1)
            console.print(f"[yellow]Epoch {epoch+1} avg loss: {avg_loss:.4f}[/yellow]")
            progress.advance(epoch_task)
    
    # Save LoRA adapters
    adapter_path = output_dir / "adapters.safetensors"
    from safetensors.mlx import save_file
    
    # Extract only LoRA parameters from model.state
    # Structure: model.layers[i].self_attn.{q,k,v,o}_proj.{lora_a, lora_b}
    lora_state = {}
    params = model.parameters()
    layers = params['model']['layers']
    for i, layer in enumerate(layers):
        if i >= 16:  # Only first 16 layers have LoRA
            break
        attn = layer['self_attn']
        for proj_name in ['q_proj', 'k_proj', 'v_proj', 'o_proj']:
            if proj_name in attn:
                proj = attn[proj_name]
                if 'lora_a' in proj:
                    lora_state[f"model.layers.{i}.self_attn.{proj_name}.lora_a"] = proj['lora_a']
                if 'lora_b' in proj:
                    lora_state[f"model.layers.{i}.self_attn.{proj_name}.lora_b"] = proj['lora_b']
    
    console.print(f"[green]Saving {len(lora_state)} LoRA parameter tensors[/green]")
    save_file(lora_state, str(adapter_path))
    console.print(f"[green]Saved LoRA adapters to {adapter_path}[/green]")
    
    # Save config
    with open(output_dir / "adapter_config.yaml", "w") as f:
        yaml.dump(config["lora"], f)
    
    console.print("[bold green]Training complete![/bold green]")
    return output_dir

def main():
    parser = argparse.ArgumentParser(description="MLX LoRA fine-tuning for Apple Silicon")
    parser.add_argument("--config", default="finetune/config.yaml", help="Config YAML path")
    args = parser.parse_args()
    
    train(Path(args.config))

if __name__ == "__main__":
    main()