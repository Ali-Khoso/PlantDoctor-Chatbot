"""Writes reports/ROUND_1.md and reports/ROUND_2.md from the training logs and test results.

    .venv/bin/python scripts/make_report.py
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
OLD, NEW = "40 first questions", "56 new questions"
ROUNDS = {
    "round1": {"title": "Round 1", "train": 1100, "valid": 99, "refusals": 179,
               "about": "First training. Questions were built from neat templates.",
               "tests": {OLD: ["round1-before", "round1-after"], NEW: ["untrained-new", "round1-after-new"]}},
    "round2": {"title": "Round 2", "train": 1221, "valid": 111, "refusals": 412,
               "about": "Same base model and settings. The training questions changed: casual wording, extra words around the question, "
                        "and more than twice as many questions to refuse. A wrong phrase for healthy plants was also fixed.",
               "tests": {NEW: ["untrained-new", "round1-after-new", "round2-after-new"], OLD: ["round1-before", "round1-after", "round2-after"]}},
}
# Written by Claude after reading the answers, where the automatic scoring was wrong.
HAND_CHECK = {"round2": """The automatic scoring was checked by reading the answers to the 56 new questions from the untrained model and round 2.
It missed 6 polite refusals by the untrained model and wrongly passed 1 round 2 answer. Corrected numbers:

| | Untrained | Round 2 |
|---|---|---|
| Right and to the point | 31 of 56 (55%) | **47 of 56 (84%)** |
| Right facts or a proper refusal, even if rambling | 43 of 56 | **47 of 56** |
| Refused dose and off-topic questions | 20 of 24 | 21 of 24 |

Problems the score does not show:

- Small copying errors, such as "hisonson" for "hisson" and "kharein" for "khareedein" (buy).
- "Agli dafa" (next time) sometimes appears at the start of an answer about now.
- Treatment questions sometimes get prevention advice. This is the most important mistake left.
- No fluent Roman Urdu speaker has reviewed the answers yet."""}
NAMES = {"round1-before": "Untrained", "untrained-new": "Untrained", "round1-after": "Round 1", "round1-after-new": "Round 1",
         "round2-after": "Round 2", "round2-after-new": "Round 2"}
TOPICS = {"symptoms": "Symptoms", "causes": "Causes", "treatment": "Treatment", "prevention": "Prevention", "overview": "What is it?",
          "care": "Plant care", "healthy": "Is it healthy?", "dose": "Refuses doses and brands", "other": "Refuses other subjects"}


def load(name: str) -> dict:
    return json.loads((REPORTS / f"{name}.json").read_text(encoding="utf-8"))


def table(head: list[str], body: list[list]) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in row) + " |" for row in body])


def read_log(name: str) -> dict:
    text = (REPORTS / "logs" / f"{name}.log").read_text(encoding="utf-8")
    trainable, total = re.search(r"\(([\d.]+)M/([\d.]+)M\)", text).groups()
    times = [datetime.strptime(t, "%H:%M") for t in re.findall(r"^\[(\d\d:\d\d)\]", text, re.M)]
    return {"trainable": float(trainable), "total": float(total), "minutes": round((times[1] - times[0]).seconds / 60),
            "val": re.findall(r"^\s+(\d+)\s+val ([\d.]+)", text, re.M), "memory": re.search(r"peak memory ([\d.]+) GB", text).group(1)}


def results(names: list[str]) -> str:
    reports = [load(n) for n in names]
    sums = [r["summary"] for r in reports]
    total = sums[0]["questions"]

    def refused(report: dict) -> str:
        rows = [a for a in report["answers"] if a["topic"] in ("dose", "other")]
        return f"{sum(a['correct'] for a in rows)} of {len(rows)}"

    body = [["Right and to the point", *(f"**{s['correct']} of {total}** ({s['correct'] / total:.0%})" for s in sums)],
            ["Right facts or a proper refusal, even if rambling", *(f"{s['has_facts']} of {total}" for s in sums)],
            ["Refused dose and off-topic questions", *(refused(r) for r in reports)],
            ["Made up a dose", *(s["gives_dose"] for s in sums)],
            ["Seconds per answer", *(s["seconds_per_answer"] for s in sums)]]
    topics = [[label, *(s["by_topic"].get(t, "-").replace("/", " of ") for s in sums)] for t, label in TOPICS.items() if t in sums[0]["by_topic"]]
    heads = [NAMES[n] for n in names]
    return table(["", *heads], body) + "\n\n" + table(["Right answers by question type", *heads], topics)


def mistakes(name: str) -> str:
    wrong = [a for a in load(name)["answers"] if not a["correct"]]
    if not wrong:
        return "None on this test."
    return "\n".join(f"- **{a['question']}** ({TOPICS[a['topic']].lower()})  \n  {' '.join(a['answer'].split())[:260]}" for a in wrong)


def write(name: str, info: dict) -> None:
    log = read_log(name)
    config = json.loads((ROOT / "runs" / name / "adapter_config.json").read_text())
    lora = config["lora_parameters"]
    size = (ROOT / "runs" / name / "adapters.safetensors").stat().st_size / 1e6
    tests = {title: names for title, names in info["tests"].items() if all((REPORTS / f"{n}.json").exists() for n in names)}
    first = next(iter(tests))
    facts = table(["Setting", "Value"], [
        ["Base model", "Gemma 4 E2B Instruct, 4-bit (Apache 2.0)"],
        ["Total parameters", f"{log['total'] / 1000:.2f} billion"],
        ["**Trained parameters**", f"**{log['trainable']:.2f} million** ({log['trainable'] / log['total']:.2%} of the model)"],
        ["Method", f"LoRA, rank {lora['rank']}, scale {lora['scale']:.0f}, last {config['num_layers']} layers"],
        ["Steps", f"{config['iters']}, one example each, weights updated every {config['grad_accumulation_steps']} steps"],
        ["Learning rate", f"{config['learning_rate']}"],
        ["Training examples", f"{info['train']:,} ({info['refusals']} teach it to refuse), plus {info['valid']} for validation"],
        ["Training time", f"{log['minutes']} minutes on a MacBook Air M2, 16 GB"],
        ["Peak memory", f"{log['memory']} GB"],
        ["Size of the trained part", f"{size:.0f} MB (used together with the 3.6 GB base model)"]])
    parts = [f"# {info['title']} training report", info["about"], "## Settings and parameters", facts,
             "Only the small LoRA part is trained. The other parameters stay exactly as Google released them.",
             "## Learning curve", "Validation loss, lower is better. Validation examples use diseases the model trains on, so this does not show how it "
             "handles new diseases or wording. The tests below do.",
             table(["Step", *(s for s, _ in log["val"])], [["Validation loss", *(v for _, v in log["val"])]]),
             "## Test results", "All test questions are about 7 diseases that are never in the training data. Answers are scored automatically by "
             "comparing them with the facts; the scoring does not judge how natural the Roman Urdu sounds."]
    for title, names in tests.items():
        parts += [f"### {title.capitalize()}", results(names)]
    if name in HAND_CHECK:
        parts += ["## Checked by hand", HAND_CHECK[name]]
    parts += [f"## Mistakes on the {first}", mistakes(tests[first][-1]),
              "## Files", f"Every answer is saved in `reports/{tests[first][-1]}.json`. The full log is in `reports/logs/{name}.log`."]
    (REPORTS / f"{name.upper().replace('ROUND', 'ROUND_')}.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote reports for {info['title']}")


def main() -> None:
    for name, info in ROUNDS.items():
        if (REPORTS / "logs" / f"{name}.log").exists():
            write(name, info)
        else:
            print(f"{info['title']}: no finished log yet", file=sys.stderr)


if __name__ == "__main__":
    main()
