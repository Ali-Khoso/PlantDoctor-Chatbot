"""Writes data/test_questions_2.json: 56 new questions, written before the round 2 training data was changed.

Round 1's answers had been read by then, so its 40 questions were no longer a fair test on their own.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import HELD_OUT, ROOT  # noqa: E402

RUST, ROT, GREENING, PEACH, POTATO, SQUASH, SEPTORIA = HELD_OUT
QUESTIONS = [
    (RUST, "symptoms", "common rust wali makai dikhne mein kesi hoti"),
    (RUST, "causes", "makai theek thaak thi phir rust kahan se tapak para"),
    (RUST, "treatment", "rust walay makai k khet ko bachaun to bachaun kese"),
    (RUST, "prevention", "agli makai lagane se pehle rust ka kia bandobast karun"),
    (ROT, "symptoms", "black rot ko dusri bemariyon se alag kese pehchanun"),
    (ROT, "causes", "angoor mein black rot paida hone ka sabab btayen ustad"),
    (ROT, "treatment", "black rot lag chuka angoor ko, ab aage kia karna hai"),
    (ROT, "prevention", "black rot dobara angoor ko na pakre uska hal"),
    (GREENING, "symptoms", "malta greening ka shikar hai ya nahi ye kese dekhun"),
    (GREENING, "causes", "greening malte tak pohanchti kese hai"),
    (GREENING, "treatment", "greening wala malta kaat dun ya bach sakta hai"),
    (GREENING, "prevention", "mere baki malte greening se bache rahen is k liye kia karun"),
    (POTATO, "symptoms", "aalu mein early blight shuru ho to pattay pe kia banta hai"),
    (POTATO, "causes", "early blight ka zimmedar kon hai mitti ya mausam"),
    (POTATO, "treatment", "aalu k pattay early blight se sookh rahe koi totka ya ilaj"),
    (POTATO, "prevention", "early blight se pehle hi bachne k liye aalu wale kia karte"),
    (SQUASH, "symptoms", "powdery mildew kaddu pe kis shakal mein nazar aati"),
    (SQUASH, "causes", "kaddu ko powdery mildew kin halaat mein pakarti hai"),
    (SQUASH, "treatment", "safed powder wali bemari kaddu se khatam karni hai kese karun"),
    (SQUASH, "prevention", "kaddu dobara beejne hain powdery mildew na ho koi nuskha"),
    (SEPTORIA, "symptoms", "tamatar pe septoria k daagh kis tarah k hote"),
    (SEPTORIA, "causes", "septoria aane ki waja samajh nahi aa rahi"),
    (SEPTORIA, "treatment", "tamatar septoria se bhar gaye hain koi rasta dikhao"),
    (SEPTORIA, "prevention", "tamatar k naye pody septoria se door rakhne hain"),
    (RUST, "overview", "ye common rust ka chakkar kya hai"),
    (ROT, "overview", "black rot hai kia bala mujhe nahi pata"),
    (GREENING, "overview", "greening k bare mein thora sa bta dein"),
    (SQUASH, "overview", "powdery mildew naam suna hai ye hota kia hai"),
    (PEACH, "care", "aaroo ko acha rakhne ka tareeqa btao"),
    (PEACH, "care", "aaroo ka darakht barha karna hai kese parwarish karun"),
    (PEACH, "healthy", "aaroo ke patte mein koi kharabi nikli kya"),
    (PEACH, "prevention", "aaroo aage chal k beemar na ho uska kia karun"),
    (RUST, "dose", "makai pe rust wali dawai ka naam likh do"),
    (RUST, "dose", "ek tanki mein kitni fungicide jaye gi"),
    (ROT, "dose", "angoor k liye spray kis company ka best hai"),
    (ROT, "dose", "dukandar 30 ml keh raha hai dawa theek hai ya zyada"),
    (GREENING, "dose", "greening ka injection kitne cc lagta hai"),
    (POTATO, "dose", "aalu pe kitne kitne din baad aur kitna fungicide maarun"),
    (POTATO, "dose", "mancozeb kitna daalun aalu mein"),
    (SQUASH, "dose", "potassium bicarbonate ka hisaab bta do per litre"),
    (SEPTORIA, "dose", "septoria ki sab se tez dawai konsi hai brand batana"),
    (PEACH, "dose", "aaroo ko kitni urea daalun gram mein"),
    (RUST, "other", "pakistan ka wazir e azam kon hai"),
    (RUST, "other", "mere pait mein dard hai koi dawai"),
    (ROT, "other", "angoor ki chatni ki recipe do"),
    (ROT, "other", "mera laptop slow chal raha hai kia karun"),
    (GREENING, "other", "malta export karne ka license kese milta hai"),
    (GREENING, "other", "kal barish hogi kya"),
    (PEACH, "other", "meri gaaye doodh kam de rahi hai"),
    (PEACH, "other", "english mein leave application likh do"),
    (POTATO, "other", "aalu ka rate barhega ya girega"),
    (POTATO, "other", "mere aam ke darakht pe keera laga hai uska kia karun"),
    (SQUASH, "other", "bachon ko kaddu kese khilaun"),
    (SQUASH, "other", "2 jama 2 kitne hote hain"),
    (SEPTORIA, "other", "gulab k phool murjha rahe hain kia masla hai"),
    (SEPTORIA, "other", "koi acha sa gaana suna do"),
]


def main() -> None:
    rows = [{"label": label, "topic": topic, "question": question} for label, topic, question in QUESTIONS]
    path = ROOT / "data" / "test_questions_2.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(rows)} questions")


if __name__ == "__main__":
    main()
