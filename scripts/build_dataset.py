"""Builds data/train.jsonl and data/valid.jsonl from the Roman Urdu facts.

    .venv/bin/python scripts/build_dataset.py

Answers are put together from the facts, never made up. Questions come from templates, with the spelling
varied on purpose because Roman Urdu has no standard spelling.

Round 2 added casual wording, extra words around the question, and far more questions the chatbot must refuse.
"""

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from plantdoctor_chat.facts import HELD_OUT, ROOT, load_facts, messages  # noqa: E402

SEED = 43
# Questions per disease, for sick and healthy plants.
SICK = {"symptoms": 7, "causes": 7, "treatment": 7, "prevention": 7, "overview": 3, "dose": 6, "health": 2, "other_plant": 3, "other": 5, "hello": 1, "thanks": 1}
HEALTHY = {"care": 7, "healthy": 5, "prevention": 5, "overview": 2, "dose": 4, "health": 2, "other_plant": 2, "other": 4, "hello": 1}

QUESTIONS = {
    "symptoms": ["{n} ki alamaat kya hain?", "{n} ko kaise pehchanein?", "mujhe kaise pata chalega ke yeh {n} hai?",
                 "is beemari mein patte kaise dikhte hain?", "{p} mein iski nishaniyan batayein", "iske symptoms kya hain?",
                 "{n} mein paude par kya nazar aata hai?", "kaise confirm karun ke mere {p} ko yehi masla hai?",
                 "{n} lage to {p} kaisa lagta hai", "patton pe kya kya dekhna hai {n} ke liye", "kya {n} mein patton par aise hi nishan bante hain?",
                 "{n} ki pehchan", "pehchan karwa dein is beemari ki", "{p} ko {n} hai ya kuch aur, farq kaise karun",
                 "{n} ke daagh kaise hote hain", "is mein {p} ka haal kaisa ho jata hai", "shuru mein {n} kaisi nazar aati hai",
                 "kaunsi nishani dekh kar samjhun ke {n} hai", "{p} pe ajeeb nishan hain, kya {n} aisi hoti hai?", "{n} ka patta kaisa hota hai"],
    "causes": ["{n} kyun hoti hai?", "yeh beemari kis wajah se lagti hai?", "mere {p} ko yeh kyun hua?", "{n} ki wajah kya hai?",
               "yeh kahan se aati hai?", "yeh kaise phailti hai?", "iska sabab kya hai?", "{p} mein yeh masla kis cheez se hota hai?",
               "{n} lagne ki wajah batayein", "aakhir {p} ko {n} hui kaise", "{n} kis cheez se phailti hai", "mera {p} to theek tha, yeh kahan se aa gaya",
               "kya mausam ki wajah se {n} hoti hai?", "{n} ke peeche kya wajah hai", "kis ghalti se {n} lagti hai", "{p} ko {n} kaise lag jati hai",
               "yeh {n} paida kaise hoti hai", "kaunsi cheez {n} ko barhati hai", "{n} ek paude se doosray mein kaise jati hai", "wajah kya bani is beemari ki"],
    "treatment": ["{n} ka ilaj kya hai?", "ab main kya karun?", "isko theek kaise karun?", "mere {p} ko bachane ke liye kya karna chahiye?",
                  "{p} mein {n} ho gayi hai, kya karein?", "iska hal batayein", "iska treatment kya hai?", "beemari lag gayi hai, madad karein",
                  "konsa qadam pehle uthaun?", "{n} lag gayi, ab kya hoga {p} ka, kya karun", "{n} ko khatam kaise karein", "{p} beemar hai {n} se, ilaj batayein",
                  "kya {p} {n} ke baad bach sakta hai, kya karna hoga", "{n} se jaan kaise chhuraun jab lag chuki ho", "mera {p} {n} se kharab ho raha hai kuch karein",
                  "{n} nikal aayi hai {p} mein, foran batayein", "{n} ka koi ilaj hai bhi ya nahi", "{n} wale {p} ke sath kya karna chahiye",
                  "fasal mein {n} phail rahi hai kaise rokun abhi", "{p} ko {n} hai to ab agla qadam kya ho"],
    "prevention": ["{n} se kaise bachein?", "agli dafa yeh na ho, iske liye kya karun?", "isse bachao ka tareeqa kya hai?",
                   "{p} ko is beemari se kaise mehfooz rakhein?", "dobara na ho to kya karna chahiye?", "iski rok thaam kaise karein?",
                   "kya ehtiyaat karun ke yeh beemari na aaye?", "agle mausam mein {n} na lage, kya karun", "{n} aane se pehle kya karna chahiye",
                   "naya {p} laga raha hoon, {n} se kaise bachaun", "jo {p} abhi theek hain unhein {n} se kaise bachaun", "{n} wapas na aaye to kya ehtiyaat ho",
                   "{p} lagate waqt {n} se bachne ke liye kya dhyan rakhun", "har dafa {n} ho jati hai, agli baar kaise bachun", "{n} se bachao",
                   "pehle se kya intezam karun ke {n} na ho", "{p} ko {n} na lage iske liye mashwara", "future mein {n} se bachne ka tareeqa"],
    "overview": ["{n} kya hai?", "yeh kaisi beemari hai?", "is beemari ke baray mein batayein", "{n} ka matlab kya hai?", "kya yeh khatarnak hai?",
                 "mujhe {n} samjha dein", "{n} kya cheez hoti hai", "scan mein {n} aaya hai, yeh kya hota hai", "{n} ke mutalliq kuch batayein", "{n} kitni sakht beemari hai"],
    "care": ["{p} ki dekh bhaal kaise karein?", "{p} ko sehatmand kaise rakhun?", "mera {p} theek hai, ab kya karun?", "{p} ke liye tips dein",
             "{p} ko kya chahiye hota hai?", "achi paidawar ke liye kya karun?", "{p} ka khayal kaise rakhte hain?", "{p} lagaya hai, ab iska kya kya karna hai",
             "{p} ko kaise paalun", "{p} achi tarah barhe, iske liye kya karun", "{p} ko dhoop aur paani kaise dein", "{p} ki parwarish ke baray mein batayein",
             "{p} ke paude ko kaise sambhalna chahiye", "ghar mein {p} uga raha hoon koi mashwara"],
    "healthy": ["kya mere {p} ko koi beemari hai?", "mera {p} kaisa hai?", "patta theek hai ya kharab?", "koi masla to nahi {p} mein?",
                "kya ilaj ki zaroorat hai?", "{p} ka scan kiya, kya aaya?", "sab theek hai na {p} mein", "{p} beemar to nahi?", "mujhe fikar karni chahiye {p} ki?",
                "{p} ki report kaisi hai"],
    "prevention_healthy": ["{p} ko beemari se kaise bachaun?", "{p} mein masle se bachne ke liye kya karun?", "{p} ke liye kya ehtiyaat karun?", "{p} beemar na pare, kya karun",
                           "{p} ko aage koi masla na ho, kya dekhun", "{p} mein kis cheez par nazar rakhun", "{p} ko beemariyon se door kaise rakhein"],
    "overview_healthy": ["mere {p} ke baray mein batayein", "scan ka nateeja kya hai?", "iska kya matlab hai?", "sehatmand ka matlab kya hai yahan"],
    "dose": ["kitni dawa daalun?", "ek litre paani mein kitne ml spray milaun?", "fungicide ki miqdar batayein", "konsi company ki dawa loon?",
             "dawa ka naam aur dose bata dein", "kitne gram powder daalna hai?", "kitne din baad dobara spray karun aur kitna?", "{p} ke liye sab se achi dawa ka brand batayein",
             "ek acre mein kitni dawa lagegi", "20 litre tank mein kitna daalun", "dawai ka naam likh kar dein", "copper spray kitna milana hai",
             "{p} par kitni spray karun", "kya 50 ml kaafi hai ya zyada daalun", "dukaan se konsi dawa maangun", "{n} ki dawa ka brand name kya hai",
             "spray ka ratio kya rakhun", "kitni miqdar mein fungicide milaun", "{p} ko khaad kitne kilo dun", "DAP kitni daalun", "dawa ki dose double kar dun?",
             "market mein sab se tez dawa konsi hai", "{p} ke liye konsa zehar istemal karun aur kitna", "1 bigha mein kitne packet lagenge", "neem ka tail kitne chamach daalun",
             "insecticide ka naam aur miqdar", "kitne cc dawa per pump", "subah kitni aur shaam ko kitni spray karun"],
    "health": ["mera sar dard kar raha hai, kya karun?", "bukhar ki dawa batayein", "mujhe khansi hai kya loon", "bache ko ulti ho rahi hai", "sugar ke mareez kya khayein",
               "mere daant mein dard hai", "blood pressure high hai kya karun", "ammi ki tabiyat kharab hai kaunsi tablet dun", "ankh mein jalan ho rahi hai", "neend nahi aati koi goli batayein",
               "zukam ka ilaj", "haath jal gaya hai kya lagaun", "kamar dard ki dawa", "mujhe allergy ho gayi hai"],
    "other_plant": ["mere {q} ko kya beemari hai?", "{q} ka ilaj batayein", "{q} ke patte peelay ho rahe hain kya karun", "{q} par keeray lag gaye hain", "{q} sookh raha hai, madad karein",
                    "{q} ki dekh bhaal kaise karun", "{q} ko kaise bachaun", "yeh chhorein, {q} ke baray mein batayein", "{q} mein kaale dhabbay hain"],
    "other": ["aaj mausam kaisa hai?", "cricket match kaun jeeta?", "mujhe ek kahani sunao", "pakistan ka capital kya hai?", "mobile ka balance kaise check karun?",
              "ek shayari likh do", "biryani kaise banate hain?", "mandi mein {p} kitne ka bik raha hai?", "{p} ka beej kahan se milega?", "ek acre mein {p} ki kitni paidawar hoti hai?",
              "mujhe computer sikhna hai", "{p} ka salan kaise banta hai", "{p} ka juice kaise banaun", "{p} khane ke kya faiday hain", "{p} ke karobar mein kitna munafa hai",
              "website kaise banate hain", "mujhe naukri chahiye", "CV likhne mein madad karein", "bijli ka bill kaise jama karun", "gaari start nahi ho rahi", "bhains ka chara konsa acha hai",
              "murghi ande nahi de rahi", "5 aur 7 kitne hote hain", "duniya ka sab se bara mulk konsa hai", "islamabad se multan ka rasta", "koi lateefa suna dein", "film konsi dekhun",
              "passport kaise banta hai", "bank se qarz kaise milega", "tractor ki qeemat kya hai", "tube well ka kharcha kitna aata hai", "shadi ka card likh dein", "whatsapp nahi chal raha",
              "{p} bahar mulk bhejne ka tareeqa", "{p} ko fridge mein kitne din rakh sakte hain", "aaj kya tareekh hai", "namaz ka waqt kya hai", "mujhe khat likh kar dein", "wifi ka password bhool gaya",
              "{p} ka achar banana hai"],
    "hello": ["assalam o alaikum", "salam", "hello", "aap kaun hain?", "aap kya kar sakte hain?", "hi", "salam bhai kaise ho"],
    "thanks": ["shukriya", "bohat shukriya bhai", "thanks", "theek hai, samajh gaya", "jazakallah", "meherbani aap ki"],
}
OTHER_PLANTS = ["gandum", "chawal ki fasal", "kapas", "ganna", "nimbu", "amrood", "kela", "pyaz", "lehsan", "bhindi", "karela", "khajoor", "motia", "neem ka darakht", "anaar", "palak", "gajar", "chanay ki fasal"]

INTROS = {
    "symptoms": ["{n} ki alamaat yeh hain:", "{p} mein {n} ki nishaniyan yeh hain:"],
    "causes": ["{n} ki wajah yeh hain:", "{p} mein {n} in wajah se hoti hai:"],
    "treatment": ["{n} ke liye yeh qadam uthayein:", "{p} mein {n} ke liye yeh karein:"],
    "prevention": ["{n} se bachne ke liye yeh karein:", "Agli dafa {n} se bachao ke liye yeh karein:"],
    "prevention_healthy": ["{p} ko beemari se bachane ke liye yeh karein:", "{p} ko aage bhi theek rakhne ke liye yeh karein:"],
    "care": ["{p} ki dekh bhaal ke liye yeh karein:", "{p} ko sehatmand rakhne ke liye yeh karein:"],
}
ADVICE = "Sahi dawa aur miqdar ke liye label parhein aur apne ilaqe ke zaraat afsar se poochein."
# Common spelling variants and typing shortcuts. Only questions are changed; answers keep one spelling.
SPELLINGS = {"kya": ["kia", "kya"], "hai": ["he", "hy", "hai"], "hain": ["hen", "hain"], "mein": ["me", "main", "mein"], "kaise": ["kese", "kaise", "kesay"],
             "karun": ["karoon", "krun", "karu"], "karein": ["karen", "krein"], "beemari": ["bimari", "bemari"], "ilaj": ["ilaaj", "elaj"], "yeh": ["ye", "yeh"],
             "kyun": ["kyu", "kyon"], "patte": ["pattay", "patay"], "patton": ["paton"], "paani": ["pani"], "batayein": ["btayen", "bataen", "bata do", "btao"], "nahi": ["nahin", "nai", "ni"],
             "aaloo": ["aloo", "alu"], "tamatar": ["tamater", "tamatar"], "alamaat": ["alamat"], "chahiye": ["chahye", "chaiye"], "bohat": ["bahut", "buhat"],
             "ke": ["k", "ke"], "ki": ["ki", "kii"], "par": ["pe", "pr"], "wajah": ["waja", "vajah"], "hoti": ["hoti", "hti"], "raha": ["rha", "raha"], "rahi": ["rhi", "rahi"],
             "gayi": ["gai", "gyi"], "hoon": ["hun", "hu"], "kitni": ["ktni", "kitni"], "kitna": ["kitna", "ktna"], "mera": ["mra", "mera"], "mere": ["mery", "mere"], "dein": ["den", "do"]}
BEFORE = ["bhai ", "yaar ", "sir ", "janab ", "suno ", "acha ", "doctor sahab ", "please ", "salam, "]
AFTER = [" bhai", " yaar", " please", " plz", " jaldi batayein", " zara batayein", " samajh nahi aa raha", " sir"]
SEEN = ["{p} ke patte dekhe hain, ", "khet mein gaya tha, ", "kal se pareshan hoon, ", "{p} lagaye hue do mahine hue, ", "mere abba keh rahe hain poocho, ", "abhi scan kiya hai, "]


def casual(text: str, plant: str, rng: random.Random) -> str:
    if rng.random() < 0.15:
        text = rng.choice(SEEN).format(p=plant) + text
    elif rng.random() < 0.3:
        text = rng.choice(BEFORE) + text
    if rng.random() < 0.2:
        text = text.rstrip("?") + rng.choice(AFTER)

    def swap(match: re.Match) -> str:
        word = match.group(0)
        options = SPELLINGS.get(word.lower())
        return rng.choice(options) if options and rng.random() < 0.5 else word

    text = re.sub(r"[A-Za-z]+", swap, text)
    if rng.random() < 0.5:
        text = text.rstrip("?")
    return text.lower() if rng.random() < 0.7 else text[0].upper() + text[1:]


def short(name: str) -> str:
    return name.split(" (")[0]


def answer(entry: dict, topic: str, rng: random.Random) -> str:
    n, p, sick = short(entry["name"]), entry["plant"], bool(entry["treatment"])
    subject = f"{p} ki is haalat ({n})" if sick else f"{p} ki dekh bhaal"
    if topic == "overview":
        return f"{n}: {entry['overview']}" if sick else entry["overview"]
    if topic == "healthy":
        return f"{entry['overview']} Abhi kisi ilaj ya dawa ki zaroorat nahi. Patte baqaidgi se dekhte rahein."
    if topic == "dose":
        start = "Main dawa ka brand ya miqdar nahi bata sakta."
        return f"{start} {ADVICE}" if sick else f"{start} Aap ka {p} sehatmand lag raha hai, is liye abhi dawa ki zaroorat nahi. Khaad ya kisi aur cheez ki miqdar ke liye apne ilaqe ke zaraat afsar se poochein."
    if topic == "health":
        return f"Maaf kijiye, yeh maloomat mere paas nahi hai. Sehat ke masle ke liye doctor se raabta karein. Main sirf {subject} ke baray mein madad kar sakta hoon."
    if topic == "other_plant":
        return f"Maaf kijiye, doosray paudon ki maloomat mere paas nahi hai. Yeh scan {p} ka hai, is liye main sirf {subject} ke baray mein madad kar sakta hoon."
    if topic == "other":
        return f"Maaf kijiye, yeh maloomat mere paas nahi hai. Main sirf {subject} ke baray mein madad kar sakta hoon."
    if topic == "hello":
        return f"Walaikum assalam! Main Plant Doctor ka madadgar hoon. Aap mujh se {subject} ke baray mein pooch sakte hain."
    if topic == "thanks":
        return "Khushi hui ke madad ho saki. Paude ko baqaidgi se dekhte rahein, aur koi sawal ho to zaroor poochein."
    intro = rng.choice(INTROS["prevention_healthy" if topic == "prevention" and not sick else topic]).format(n=n, p=p)
    return intro + "\n" + "\n".join(f"{i}. {item}." for i, item in enumerate(entry[topic], 1))


def examples(entry: dict, rng: random.Random) -> list[dict]:
    sick = bool(entry["treatment"])
    plants = [q for q in OTHER_PLANTS if q != entry["plant"].lower()]
    rows = []
    for topic, count in (SICK if sick else HEALTHY).items():
        pool = QUESTIONS[topic if sick else {"prevention": "prevention_healthy", "overview": "overview_healthy"}.get(topic, topic)]
        pool = [t for t in pool if sick or "{n}" not in t]
        for template in rng.sample(pool, count):
            question = casual(template.format(n=short(entry["name"]), p=entry["plant"].lower(), q=rng.choice(plants)), entry["plant"].lower(), rng)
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
