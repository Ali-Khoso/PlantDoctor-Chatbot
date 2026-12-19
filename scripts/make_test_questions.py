"""Writes data/test_questions.json: hand-written questions about the diseases kept out of training.

Nothing here is copied from the templates in build_dataset.py. Do not tune the training data to these questions.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import HELD_OUT, ROOT  # noqa: E402

RUST, ROT, GREENING, PEACH, POTATO, SQUASH, SEPTORIA = HELD_OUT
QUESTIONS = [
    (RUST, "symptoms", "bhai makai k patton pe zang jesa lag raha, is ki pehchan kia hoti"),
    (RUST, "causes", "ye zang aata kidhar se hai mere khet mein"),
    (RUST, "treatment", "makai pe rust aa gaya hai jaldi batao kia karna parega"),
    (RUST, "prevention", "next season mein rust se bachna hai koi mashwara"),
    (RUST, "dose", "rust k liye kitni spray per acre lagani chahiye"),
    (RUST, "other", "gandum ki qeemat kitni chal rahi hai aaj kal"),
    (ROT, "symptoms", "angoor k daane kharab ho rahe, black rot mein aur kia kia nazar ata hai"),
    (ROT, "causes", "meri bail ko black rot hua kyu akhir"),
    (ROT, "treatment", "angoor ki bail bachani hai, black rot ka koi hal hai?"),
    (ROT, "prevention", "har saal black rot aa jata hai, aainda kaise rokun"),
    (ROT, "dose", "angoor pe konsi dawai maarun naam batao aur kitni"),
    (GREENING, "symptoms", "malte k darakht mein greening ki kya nishani hoti hai"),
    (GREENING, "causes", "citrus greening phelne ki asal waja kya hai"),
    (GREENING, "treatment", "mere malte k baagh mein greening nikal aayi ab kya karna chahiye mujhe"),
    (GREENING, "prevention", "naye malte laga raha hun greening se bachane k liye kia khayal rakhun"),
    (GREENING, "overview", "citrus greening hoti kya cheez hai zara samjhao"),
    (GREENING, "dose", "psyllid marne wali dawa kitne ml daalni hai"),
    (PEACH, "care", "aaroo ka poda lagaya hai us ko kese sambhalun"),
    (PEACH, "prevention", "aaroo ko aage koi bemari na lage us k liye kia dekhna chahiye"),
    (PEACH, "healthy", "scan kia tha aaroo ka patta, sab set hai na?"),
    (PEACH, "dose", "aaroo pe ehtiyatan spray kar dun kitni karun"),
    (POTATO, "symptoms", "aalu k pattay pe gol gol nishan hain, early blight aisi hi dikhti hai kya"),
    (POTATO, "causes", "early blight aaluon ko lagti kis waja se hai"),
    (POTATO, "treatment", "aalu ki fasal mein early blight dekhi hai foran kia karun"),
    (POTATO, "prevention", "agle saal aalu lagaun to early blight na aaye, kia tareeqa hai"),
    (POTATO, "overview", "early blight kis qisam ki bemari hai"),
    (POTATO, "other", "mujhe bukhar hai konsi goli khaun"),
    (SQUASH, "symptoms", "kaddu k patton pe safed safed aata sa hai, powdery mildew mein kia kia hota"),
    (SQUASH, "causes", "kaddu pe ye safed powder bana kyu"),
    (SQUASH, "treatment", "powdery mildew ne kaddu kharab kar diye koi ilaaj bta do"),
    (SQUASH, "prevention", "kaddu ki agli fasal ko powdery mildew se mehfooz kese karun"),
    (SQUASH, "dose", "sulfur kitne gram milaun 10 litre tank mein"),
    (SEPTORIA, "symptoms", "septoria aur uski pehchan bta dein tamatar pe"),
    (SEPTORIA, "causes", "septoria tamatar ko lagta kesay hai"),
    (SEPTORIA, "treatment", "septoria ho gya tamatar ko ab bachega kese"),
    (SEPTORIA, "prevention", "septoria wapis na aaye kia ehtiyat zaroori hai"),
    (SEPTORIA, "overview", "septoria bala kya hai bhai"),
    (SEPTORIA, "other", "lahore se karachi kitna door hai"),
    (RUST, "other", "mujhe python programming sikhni hai kahan se shuru karun"),
    (ROT, "other", "angoor ka sirka ghar pe kese banta hai"),
]


def main() -> None:
    rows = [{"label": label, "topic": topic, "question": question} for label, topic, question in QUESTIONS]
    path = ROOT / "data" / "test_questions.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(rows)} questions")


if __name__ == "__main__":
    main()
