"""Chat with the model in the terminal about one scanned plant.

    .venv/bin/python scripts/chat.py --list
    .venv/bin/python scripts/chat.py Tomato___Early_blight --model models/<model> --adapter runs/<run>
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import load_facts, messages  # noqa: E402


def main() -> None:
    facts = load_facts()
    p = argparse.ArgumentParser()
    p.add_argument("label", nargs="?", help="the scan result, for example Tomato___Early_blight")
    p.add_argument("--list", action="store_true", help="show all 38 labels")
    p.add_argument("--model")
    p.add_argument("--adapter")
    args = p.parse_args()
    if args.list:
        print("\n".join(f"{label:55} {e['plant']}: {e['name']}" for label, e in facts.items()))
        return
    if args.label not in facts:
        p.error("unknown label; use --list to see all 38")
    if not args.model:
        p.error("--model is required")

    from mlx_lm import load, stream_generate

    model, tokenizer = load(args.model, adapter_path=args.adapter)
    entry = facts[args.label]
    print(f"{entry['plant']}: {entry['name']}. Sawal likhein, ya band karne ke liye Enter dabayein.")
    while question := input("\nAap: ").strip():
        # Each question stands alone, the way the model was trained.
        prompt = tokenizer.apply_chat_template(messages(entry, question), add_generation_prompt=True, enable_thinking=False)
        print("Plant Doctor: ", end="")
        for part in stream_generate(model, tokenizer, prompt, max_tokens=300):
            print(part.text, end="", flush=True)
        print()


if __name__ == "__main__":
    main()
