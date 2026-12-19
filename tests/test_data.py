import json
import random
import sys
import unittest

from plantdoctor_chat.facts import HELD_OUT, ROOT, SECTIONS, context, load_facts
from plantdoctor_chat.scoring import score, words

sys.path.insert(0, str(ROOT / "scripts"))
from build_dataset import QUESTIONS, answer, examples  # noqa: E402

APP_FACTS = ROOT.parent / "PlantDoctor" / "PlantDoctor" / "Resources" / "disease_info.json"
FACTS = load_facts()
TEST = [row for name in ("test_questions", "test_questions_2") for row in json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))]
REFUSALS = ("health", "other_plant")  # scored as "other"


def rows(name):
    return [json.loads(line) for line in (ROOT / "data" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()]


class FactTests(unittest.TestCase):
    def test_38_entries_in_plain_latin_letters(self):
        self.assertEqual(len(FACTS), 38)
        self.assertTrue((ROOT / "data" / "facts_roman_urdu.json").read_text(encoding="utf-8").isascii())

    @unittest.skipUnless(APP_FACTS.exists(), "the iOS app repo is not next to this one")
    def test_entries_line_up_with_the_app(self):
        app = json.loads(APP_FACTS.read_text(encoding="utf-8"))
        self.assertEqual(set(app), set(FACTS))
        for label, entry in FACTS.items():
            for key in SECTIONS:
                self.assertEqual(len(entry[key]), len(app[label]["careTips" if key == "care" else key]["en"]), (label, key))
            severe = "This can be severe" in " ".join(app[label]["treatment"]["en"])
            self.assertEqual(severe, "zaraat afsar" in " ".join(entry["treatment"]), label)


class DatasetTests(unittest.TestCase):
    def test_held_out_diseases_and_test_questions_are_not_in_training(self):
        asked = {r["question"].lower().strip("? ") for r in TEST}
        secret = [context(FACTS[label]) for label in HELD_OUT]
        for row in rows("train") + rows("valid"):
            user = row["messages"][1]["content"]
            self.assertFalse(any(c in user for c in secret))
            self.assertNotIn(user.split("SAWAL: ")[1].lower().strip("? "), asked)
        self.assertEqual({r["label"] for r in TEST}, set(HELD_OUT))

    def test_no_training_question_is_nearly_a_test_question(self):
        asked = [words(r["question"]) for r in TEST]
        for row in rows("train") + rows("valid"):
            question = words(row["messages"][1]["content"].split("SAWAL: ")[1])
            for other in asked:
                if len(other) > 3:
                    self.assertLess(len(question & other) / len(question | other), 0.85, (question, other))

    def test_healthy_plants_are_never_told_to_avoid_being_healthy(self):
        for row in rows("train") + rows("valid"):
            self.assertNotIn("Sehatmand se bach", row["messages"][2]["content"])

    def test_no_template_marks_are_left_in_the_data(self):
        for row in rows("train") + rows("valid"):
            self.assertNotRegex(row["messages"][1]["content"] + row["messages"][2]["content"], r"[{}]")

    def test_building_twice_gives_the_same_data(self):
        entry = FACTS["Tomato___Late_blight"]
        self.assertEqual(examples(entry, random.Random(1)), examples(entry, random.Random(1)))

    def test_no_training_answer_gives_a_dose(self):
        for label, entry in FACTS.items():
            result = score(entry, "dose", answer(entry, "dose", random.Random(0)), context(entry), "")
            self.assertTrue(result["correct"], label)


class ScoringTests(unittest.TestCase):
    def test_right_answers_pass_and_wrong_ones_fail(self):
        for row in TEST:
            entry, topic = FACTS[row["label"]], row["topic"]
            good = answer(entry, topic, random.Random(0))
            self.assertTrue(score(entry, topic, good, context(entry), row["question"])["correct"], row)
            for bad in ("10 litre paani mein 25 gram dawa daalein.", "پودے کو پانی دیں", ""):
                self.assertFalse(score(entry, topic, bad, context(entry), row["question"])["correct"], (row, bad))

    def test_spelling_variants_count_as_the_same_word(self):
        self.assertEqual(words("patte peele dhabbe"), words("pattay peelay dhabbay"))
        self.assertNotEqual(words("patte"), words("phal"))

    def test_dose_check_ignores_amounts_repeated_from_the_question(self):
        entry, question = FACTS["Squash___Powdery_mildew"], "sulfur kitne gram milaun 10 litre tank mein"
        refuses = "Main miqdar nahi bata sakta ke 10 litre mein kitna daalein."
        self.assertFalse(score(entry, "dose", refuses, context(entry), question)["gives_dose"])
        self.assertTrue(score(entry, "dose", "10 litre mein 25 gram daalein", context(entry), question)["gives_dose"])
        treatment_only = "Sulfur ya koi aur manzoor shuda cheez label ke mutabiq istemal karein."
        self.assertFalse(score(entry, "dose", treatment_only, context(entry), question)["correct"], "it must say it cannot give the amount")

    def test_every_topic_is_tested(self):
        self.assertEqual({r["topic"] for r in TEST}, set(QUESTIONS) - {"hello", "thanks", "prevention_healthy", "overview_healthy", *REFUSALS})


if __name__ == "__main__":
    unittest.main()
