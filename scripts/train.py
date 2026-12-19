"""Fine-tunes the base model on the plant questions with LoRA (small add-on weights; the base model stays as it is).

    .venv/bin/python scripts/train.py                       # full run
    .venv/bin/python scripts/train.py --iters 10 --name smoke

Writes runs/<name>/: adapters.safetensors (the trained part), a copy every 50 steps, and adapter_config.json.
"""

import argparse
import sys
import types
from pathlib import Path

import mlx.core as mx
from mlx_lm import lora
from mlx_lm.tuner.datasets import ChatDataset

ROOT = Path(__file__).resolve().parent.parent


def process(self, row):
    """Same as mlx-lm's version, but with thinking mode off, so training prompts match the chat prompts exactly."""
    messages = row["messages"]
    tokens = self.tokenizer.apply_chat_template(messages, return_dict=False, enable_thinking=False)
    prompt = self.tokenizer.apply_chat_template(messages[:-1], add_generation_prompt=True, return_dict=False, enable_thinking=False)
    if tokens[:len(prompt)] != prompt:
        raise ValueError("The training prompt does not match the chat prompt")
    return tokens, len(prompt)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=str(ROOT / "models" / "gemma-4-e2b-it-4bit"))
    p.add_argument("--name", default="gemma-e2b")
    p.add_argument("--iters", type=int, default=1100, help="one example per step; 1,100 is one pass over the data")
    p.add_argument("--layers", type=int, default=16)
    p.add_argument("--lr", type=float, default=2e-4)
    args = p.parse_args()

    # Keeps a 16 GB Mac usable while this runs.
    mx.set_memory_limit(9 * 1024**3)
    mx.set_cache_limit(1024**3)
    ChatDataset.process = process

    settings = {
        **lora.CONFIG_DEFAULTS, "model": args.model, "train": True, "data": str(ROOT / "data"), "mask_prompt": True,
        "batch_size": 1, "grad_accumulation_steps": 4, "grad_checkpoint": True, "num_layers": args.layers,
        "iters": args.iters, "learning_rate": args.lr, "lora_parameters": {"rank": 8, "dropout": 0.0, "scale": 10.0},
        "steps_per_report": 20 if args.iters > 100 else 2, "steps_per_eval": 200, "val_batches": 25 if args.iters > 100 else 2,
        "save_every": 50, "max_seq_length": 1024, "seed": 42, "adapter_path": str(ROOT / "runs" / args.name),
    }
    lora.run(types.SimpleNamespace(**settings))
    print(f"peak memory {mx.get_peak_memory() / 1e9:.1f} GB", file=sys.stderr)


if __name__ == "__main__":
    main()
