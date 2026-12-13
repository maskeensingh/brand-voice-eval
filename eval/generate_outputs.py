"""Generate measured outputs sequentially; one 7B model in memory."""

import argparse, json, time, hashlib
from pathlib import Path
import mlx.core as mx
from mlx_lm import load, stream_generate
from mlx_lm.sample_utils import make_sampler


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--adapter")
    p.add_argument("--output", required=True)
    a = p.parse_args()
    model_id = "mlx-community/Qwen2.5-7B-Instruct-4bit"
    revision = "c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed"
    model, tok = load(model_id, adapter_path=a.adapter, revision=revision)
    model.eval()
    mx.random.seed(42)
    examples = json.loads(Path("finetune/examples.json").read_text())
    outputs = {}
    runs = []
    for d in examples:
        prompt = tok.apply_chat_template(
            [{"role": "user", "content": d["prompt"]}],
            tokenize=False,
            add_generation_prompt=True,
        )
        pt = len(tok.encode(prompt))
        limit = min(320, 1024 - pt)
        if limit < 64:
            raise ValueError("Prompt leaves insufficient context")
        start = time.monotonic()
        text = ""
        last = None
        for item in stream_generate(
            model, tok, prompt=prompt, max_tokens=limit, sampler=make_sampler(temp=0)
        ):
            text += item.text
            last = item
        outputs[d["id"]] = text
        runs.append(
            {
                "id": d["id"],
                "split": d["split"],
                "seconds": time.monotonic() - start,
                "prompt_tokens": pt,
                "output_tokens": last.generation_tokens,
                "truncated": last.generation_tokens >= limit,
            }
        )
        Path(a.output).write_text(json.dumps(outputs, indent=2))
        print(d["id"], runs[-1], flush=True)
        mx.clear_cache()
    meta = {
        "model": model_id,
        "revision": revision,
        "adapter": a.adapter,
        "seed": 42,
        "temperature": 0,
        "runs": runs,
        "examples_sha256": hashlib.sha256(
            Path("finetune/examples.json").read_bytes()
        ).hexdigest(),
    }
    Path(a.output + ".meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
