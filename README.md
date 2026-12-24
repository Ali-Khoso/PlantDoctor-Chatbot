# Plant Doctor Chatbot

A small language model, fine-tuned on a Mac, that answers plant-care questions in **Roman Urdu**. This is project 3 of 3 in the
Plant Doctor portfolio:

1. [Plant Doctor iOS app](https://github.com/Ali-Khoso/PlantDoctor): the offline iPhone app.
2. [Plant Doctor Model](https://github.com/Ali-Khoso/PlantDoctor-Model): the leaf disease classifier.
3. **Plant Doctor Chatbot** (this repo): questions and answers about a scanned plant. Not connected to the app yet.

> **Sawal:** tamatar septoria se bhar gaye hain koi rasta dikhao
>
> **Jawab:** Septoria leaf spot ke liye yeh qadam uthayein: 1. Neeche ke dhabbon wale patte hata dein. 2. Mitti par mulch bichayein
> aur paani sirf jarr mein dein. 3. Agar phailti rahe to maqami tor par manzoor shuda fungicide label ke mutabiq istemal karein.

## How it works

The app already knows the plant and disease from the scan. The facts for that disease are put in the prompt, and the model picks out the
part that answers the question. It is trained to refuse doses, brand names, health questions and other subjects.

| | |
|---|---|
| Base model | Gemma 4 E2B Instruct, 4-bit (Apache 2.0), 4.63 billion parameters |
| Trained part | LoRA, 6.82 million parameters (0.15%), 27 MB |
| Training | 700 steps, 38 minutes on an M2 Mac with 16 GB |

## Results

56 new questions about 7 diseases that are never in the training data, checked by hand:

| | Untrained | Round 2 |
|---|---|---|
| Right and to the point | 55% | **84%** |
| Refused dose and off-topic questions | 20 of 24 | 21 of 24 |
| Made up a dose | 0 | 0 |

Full reports: [round 1](reports/ROUND_1.md), [round 2](reports/ROUND_2.md).

**Limits.** About 1 answer in 6 is still wrong. The most serious kind gives prevention tips when asked for treatment. The answers and the facts
have not been reviewed by an agriculture expert or a Roman Urdu editor, so this is a learning project and not advice to act on.

## Download the project

**Clone it with Git:**

```bash
git clone https://github.com/Ali-Khoso/PlantDoctor-Chatbot.git
cd PlantDoctor-Chatbot
```

**Or download it without Git:** click the green **Code** button at the top of this page, choose **Download ZIP**, extract it and open the `PlantDoctor-Chatbot-main` folder.

## Quick start

Needs a Mac with Apple Silicon, Python 3.12 and about 5 GB of disk. The trained part (`runs/`) is not in the repo, so train it first.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/hf download mlx-community/gemma-4-e2b-it-4bit --local-dir models/gemma-4-e2b-it-4bit
.venv/bin/python scripts/build_dataset.py
.venv/bin/python scripts/train.py --iters 700 --name round2
.venv/bin/python scripts/chat.py Tomato___Early_blight
.venv/bin/python -m unittest discover -s tests -t .
```

`scripts/chat.py --list` shows all 38 plants and diseases.

## Project layout

```text
data/               Roman Urdu facts for 38 classes, training examples, two test sets
plantdoctor_chat/   prompt and scoring, shared by every script
scripts/            build the data, train, evaluate, chat, make the reports
reports/            report, log and every answer for each round
tests/              checks on the data and the scoring
```
