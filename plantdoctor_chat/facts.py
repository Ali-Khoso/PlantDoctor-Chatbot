"""The Roman Urdu facts and the prompt. Training, testing and chatting all build prompts here, so they match."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS_PATH = ROOT / "data" / "facts_roman_urdu.json"

SYSTEM = (
    "Aap Plant Doctor ke madadgar hain. Sirf di gayi MALOOMAT se, saada Roman Urdu mein jawab dein. "
    "Jo baat MALOOMAT mein nahi, saaf keh dein ke aap ke paas nahi hai. "
    "Dawa ka brand ya miqdar kabhi na batayein."
)

SECTIONS = {"symptoms": "ALAMAAT", "causes": "WAJOOHAT", "treatment": "ILAJ", "prevention": "BACHAO", "care": "DEKH BHAAL"}

# Never in the training data, so the test shows whether the model reads the facts instead of reciting them.
HELD_OUT = (
    "Corn_(maize)___Common_rust_", "Grape___Black_rot", "Orange___Haunglongbing_(Citrus_greening)", "Peach___healthy",
    "Potato___Early_blight", "Squash___Powdery_mildew", "Tomato___Septoria_leaf_spot",
)


def load_facts() -> dict[str, dict]:
    return json.loads(FACTS_PATH.read_text(encoding="utf-8"))


def context(entry: dict) -> str:
    lines = [f"PAUDA: {entry['plant']}", f"HAALAT: {entry['name']}", f"KHULASA: {entry['overview']}"]
    for key, title in SECTIONS.items():
        if entry[key]:
            lines.append(f"{title}:")
            lines += [f"- {item}" for item in entry[key]]
    return "\n".join(lines)


def messages(entry: dict, question: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"MALOOMAT:\n{context(entry)}\n\nSAWAL: {question}"},
    ]
