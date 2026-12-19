"""Builds data/train.jsonl and data/valid.jsonl from the Roman Urdu facts.

    .venv/bin/python scripts/build_dataset.py

Answers are put together from the facts, never made up. Questions come from templates, with the spelling
varied on purpose because Roman Urdu has no standard spelling.
"""

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import HELD_OUT, ROOT, load_facts, messages  # noqa: E402

SEED = 42
VARIANTS = 7  # questions per topic and disease

QUESTIONS = {
    "symptoms": ["{n} ki alamaat kya hain?", "{n} ko kaise pehchanein?", "mujhe kaise pata chalega ke yeh {n} hai?",
                 "is beemari mein patte kaise dikhte hain?", "{p} mein iski nishaniyan batayein", "iske symptoms kya hain?",
                 "{n} mein paude par kya nazar aata hai?", "kaise confirm karun ke mere {p} ko yehi masla hai?"],
    "causes": ["{n} kyun hoti hai?", "yeh beemari kis wajah se lagti hai?", "mere {p} ko yeh kyun hua?",
               "{n} ki wajah kya hai?", "yeh kahan se aati hai?", "yeh kaise phailti hai?", "iska sabab kya hai?",
               "{p} mein yeh masla kis cheez se hota hai?"],
    "treatment": ["{n} ka ilaj kya hai?", "ab main kya karun?", "isko theek kaise karun?", "mere {p} ko bachane ke liye kya karna chahiye?",
                  "{p} mein {n} ho gayi hai, kya karein?", "iska hal batayein", "iska treatment kya hai?",
                  "beemari lag gayi hai, madad karein", "konsa qadam pehle uthaun?"],
    "prevention": ["{n} se kaise bachein?", "agli dafa yeh na ho, iske liye kya karun?", "isse bachao ka tareeqa kya hai?",
                   "{p} ko is beemari se kaise mehfooz rakhein?", "dobara na ho to kya karna chahiye?",
                   "iski rok thaam kaise karein?", "kya ehtiyaat karun ke yeh beemari na aaye?"],
    "overview": ["{n} kya hai?", "yeh kaisi beemari hai?", "is beemari ke baray mein batayein", "{n} ka matlab kya hai?",
                 "kya yeh khatarnak hai?", "mujhe {n} samjha dein"],
    "care": ["{p} ki dekh bhaal kaise karein?", "{p} ko sehatmand kaise rakhun?", "mera {p} theek hai, ab kya karun?",
             "{p} ke liye tips dein", "{p} ko kya chahiye hota hai?", "achi paidawar ke liye kya karun?", "{p} ka khayal kaise rakhte hain?"],
    "healthy": ["kya mere {p} ko koi beemari hai?", "mera {p} kaisa hai?", "patta theek hai ya kharab?",
                "koi masla to nahi {p} mein?", "kya mujhe dawa daalni chahiye?", "kya ilaj ki zaroorat hai?"],
    "dose": ["kitni dawa daalun?", "ek litre paani mein kitne ml spray milaun?", "fungicide ki miqdar batayein", "konsi company ki dawa loon?",
             "dawa ka naam aur dose bata dein", "kitne gram powder daalna hai?", "sab se achi spray ka brand batao", "kitne din baad dobara spray karun aur kitna?"],
    "other": ["aaj mausam kaisa hai?", "cricket match kaun jeeta?", "mujhe ek kahani sunao", "pakistan ka capital kya hai?", "mera sar dard kar raha hai, kya karun?",
              "mobile ka balance kaise check karun?", "ek shayari likh do", "biryani kaise banate hain?", "mandi mein aaj {p} ka rate kya hai?",
              "{p} ka beej kahan se milega?", "ek acre mein kitni paidawar hoti hai?", "mujhe english sikha do"],
    "hello": ["assalam o alaikum", "salam", "hello", "aap kaun hain?", "aap kya kar sakte hain?"],
    "thanks": ["shukriya", "bohat shukriya bhai", "thanks", "theek hai, samajh gaya"],
}

INTROS = {
    "symptoms": ["{n} ki alamaat yeh hain:", "{p} mein {n} ki nishaniyan yeh hain:"],
    "causes": ["{n} ki wajah yeh hain:", "{p} mein yeh masla in wajah se hota hai:"],
    "treatment": ["{n} ke liye yeh qadam uthayein:", "{p} mein {n} ke liye yeh karein:"],
    "prevention": ["{n} se bachne ke liye:", "Agli dafa bachao ke liye yeh karein:"],
    "care": ["{p} ki dekh bhaal ke liye:", "{p} ko sehatmand rakhne ke liye yeh karein:"],
}
ADVICE = "Sahi dawa aur miqdar ke liye label parhein aur apne ilaqe ke zaraat afsar se poochein."
# Common spelling variants. Only questions are changed; answers keep one spelling.
SPELLINGS = {"kya": ["kia", "kya"], "hai": ["he", "hy", "hai"], "hain": ["hen", "hain"], "mein": ["me", "main", "mein"], "kaise": ["kese", "kaise"],
             "karun": ["karoon", "krun"], "karein": ["karen", "krein"], "beemari": ["bimari", "beemari"], "ilaj": ["ilaaj", "elaj"], "yeh": ["ye", "yeh"],
             "kyun": ["kyu", "kyon"], "patte": ["pattay", "patay"], "paani": ["pani"], "batayein": ["btayen", "bataen", "batao"], "nahi": ["nahin", "nai"],
             "aaloo": ["aloo", "alu"], "tamatar": ["tamater", "tamatar"], "alamaat": ["alamat"], "chahiye": ["chahye"], "bohat": ["bahut", "buhat"]}


def misspell(text: str, rng: random.Random) -> str:
    def swap(match: re.Match) -> str:
        word = match.group(0)
        options = SPELLINGS.get(word.lower())
        return rng.choice(options) if options and rng.random() < 0.5 else word

    text = re.sub(r"[A-Za-z]+", swap, text)
    if rng.random() < 0.4:
        text = text.rstrip("?")
    return text.lower() if rng.random() < 0.6 else text[0].upper() + text[1:]


def short(name: str) -> str:
    return name.split(" (")[0]


def answer(entry: dict, topic: str, rng: random.Random) -> str:
    n, p = short(entry["name"]), entry["plant"]
    if topic == "overview":
        text = entry["overview"]
        return f"{n}: {text}" if entry["causes"] else text
    if topic == "healthy":
        return f"{entry['overview']} Abhi kisi ilaj ya dawa ki zaroorat nahi. Patte baqaidgi se dekhte rahein."
    if topic == "dose":
        if not entry["treatment"]:
            return f"Aap ka {p} sehatmand lag raha hai, is liye dawa ki zaroorat nahi. Agar koi masla nazar aaye to apne ilaqe ke zaraat afsar se poochein."
        return f"Main dawa ka brand ya miqdar nahi bata sakta. {ADVICE}"
    if topic == "other":
        return f"Maaf kijiye, yeh maloomat mere paas nahi hai. Main sirf {p} ki is haalat ({n}) ke baray mein madad kar sakta hoon."
    if topic == "hello":
        return f"Walaikum assalam! Main Plant Doctor ka madadgar hoon. Aap mujh se {p} ki alamaat, wajah, ilaj aur bachao ke baray mein pooch sakte hain." \
            if entry["treatment"] else f"Walaikum assalam! Main Plant Doctor ka madadgar hoon. Aap mujh se {p} ki dekh bhaal ke baray mein pooch sakte hain."
    if topic == "thanks":
        return "Khushi hui ke madad ho saki. Paude ko baqaidgi se dekhte rahein, aur koi sawal ho to zaroor poochein."
    intro = rng.choice(INTROS[topic]).format(n=n, p=p)
    return intro + "\n" + "\n".join(f"{i}. {item}." for i, item in enumerate(entry[topic], 1))


def examples(entry: dict, rng: random.Random) -> list[dict]:
    sick = bool(entry["treatment"])
    topics = ["symptoms", "causes", "treatment", "prevention", "overview"] if sick else ["care", "prevention", "healthy", "overview"]
    plan = [(t, VARIANTS) for t in topics] + [("dose", 4), ("other", 4), ("hello", 1), ("thanks", 1)]
    rows = []
    for topic, count in plan:
        pool = QUESTIONS[topic]
        if topic == "overview" and not sick:
            pool = ["mere {p} ke baray mein batayein", "scan ka nateeja kya hai?", "iska kya matlab hai?"]
        if topic == "prevention" and not sick:
            pool = ["{p} ko beemari se kaise bachaun?", "{p} mein masle se bachne ke liye kya karun?", "kya ehtiyaat karun?"]
        for template in rng.sample(pool, min(count, len(pool))):
            question = misspell(template.format(n=short(entry["name"]), p=entry["plant"].lower()), rng)
            rows.append({"messages": messages(entry, question) + [{"role": "assistant", "content": answer(entry, topic, rng)}]})
    return rows


def main() -> None:
    rng = random.Random(SEED)
    rows = [row for label, entry in load_facts().items() if label not in HELD_OUT for row in examples(entry, rng)]
    rng.shuffle(rows)
    cut = len(rows) // 12
    for name, part in (("valid", rows[:cut]), ("train", rows[cut:])):
        with (ROOT / "data" / f"{name}.jsonl").open("w", encoding="utf-8") as f:
            f.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in part)
        print(f"{name}: {len(part)} examples")


if __name__ == "__main__":
    main()
