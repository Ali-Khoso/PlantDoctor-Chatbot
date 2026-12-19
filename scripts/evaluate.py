"""Asks a model the test questions and checks the answers.

    .venv/bin/python scripts/evaluate.py models/Qwen3.5-2B-MLX-4bit --name base-qwen-2b
    .venv/bin/python scripts/evaluate.py models/Qwen3.5-2B-MLX-4bit --adapter runs/qwen-2b --name tuned-qwen-2b

Writes reports/<name>.json with every answer, so they can be read by a person too.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import ROOT, context, load_facts, messages  # noqa: E402
from plantdoctor_chat.scoring import score  # noqa: E402


def ask(args: argparse.Namespace, facts: dict) -> tuple[list[dict], float]:
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    model, tokenizer = load(args.model, adapter_path=args.adapter)
    rows = json.loads((ROOT / "data" / args.questions).read_text(encoding="utf-8"))
    rows = rows[::max(1, len(rows) // args.limit)] if args.limit else rows
    start = time.time()
    for row in rows:
        prompt = tokenizer.apply_chat_template(messages(facts[row["label"]], row["question"]), add_generation_prompt=True, enable_thinking=False)
        row["answer"] = generate(model, tokenizer, prompt, max_tokens=300, sampler=make_sampler(temp=0.0)).strip()
    return rows, round((time.time() - start) / len(rows), 2)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("model", nargs="?")
    p.add_argument("--adapter")
    p.add_argument("--name", required=True)
    p.add_argument("--questions", default="test_questions_2.json", help="file in data/")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--rescore", action="store_true", help="score the saved answers in reports/<name>.json again, without the model")
    args = p.parse_args()
    if not args.rescore and not args.model:
        p.error("give a model, or use --rescore")

    facts, path = load_facts(), ROOT / "reports" / f"{args.name}.json"
    if args.rescore:
        saved = json.loads(path.read_text(encoding="utf-8"))
        rows = [{k: r[k] for k in ("label", "topic", "question", "answer")} for r in saved["answers"]]
        model, adapter, seconds = (saved["summary"][k] for k in ("model", "adapter", "seconds_per_answer"))
    else:
        rows, seconds = ask(args, facts)
        model, adapter = Path(args.model).name, args.adapter

    results = []
    for row in rows:
        entry = facts[row["label"]]
        results.append({**row, **score(entry, row["topic"], row["answer"], context(entry), row["question"])})
    topics: dict[str, list[bool]] = {}
    for r in results:
        topics.setdefault(r["topic"], []).append(r["correct"])
    summary = {"name": args.name, "model": model, "adapter": adapter, "questions": len(results),
               "correct": sum(r["correct"] for r in results), "has_facts": sum(r["has_facts"] for r in results),
               "gives_dose": sum(r["gives_dose"] for r in results), "not_latin": sum(not r["latin"] for r in results),
               "from_facts": round(sum(r["from_facts"] for r in results) / len(results), 3),
               "seconds_per_answer": seconds, "by_topic": {t: f"{sum(v)}/{len(v)}" for t, v in topics.items()}}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps({"summary": summary, "answers": results}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
