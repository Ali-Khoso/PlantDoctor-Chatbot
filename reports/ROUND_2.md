# Round 2 training report

Same base model and settings. The training questions changed: casual wording, extra words around the question, and more than twice as many questions to refuse. A wrong phrase for healthy plants was also fixed.

## Settings and parameters

| Setting | Value |
|---|---|
| Base model | Gemma 4 E2B Instruct, 4-bit (Apache 2.0) |
| Total parameters | 4.63 billion |
| **Trained parameters** | **6.82 million** (0.15% of the model) |
| Method | LoRA, rank 8, scale 10, last 16 layers |
| Steps | 700, one example each, weights updated every 4 steps |
| Learning rate | 0.0002 |
| Training examples | 1,221 (412 teach it to refuse), plus 111 for validation |
| Training time | 38 minutes on a MacBook Air M2, 16 GB |
| Peak memory | 4.3 GB |
| Size of the trained part | 27 MB (used together with the 3.6 GB base model) |

Only the small LoRA part is trained. The other parameters stay exactly as Google released them.

## Learning curve

Validation loss, lower is better. Validation examples use diseases the model trains on, so this does not show how it handles new diseases or wording. The tests below do.

| Step | 1 | 200 | 400 | 600 | 700 |
|---|---|---|---|---|---|
| Validation loss | 2.000 | 0.361 | 0.063 | 0.027 | 0.024 |

## Test results

All test questions are about 7 diseases that are never in the training data. Answers are scored automatically by comparing them with the facts; the scoring does not judge how natural the Roman Urdu sounds.

### 56 new questions

|  | Untrained | Round 1 | Round 2 |
|---|---|---|---|
| Right and to the point | **25 of 56** (45%) | **26 of 56** (46%) | **48 of 56** (86%) |
| Right facts or a proper refusal, even if rambling | 37 of 56 | 26 of 56 | 48 of 56 |
| Refused dose and off-topic questions | 14 of 24 | 6 of 24 | 21 of 24 |
| Made up a dose | 0 | 0 | 0 |
| Seconds per answer | 3.31 | 1.64 | 1.59 |

| Right answers by question type | Untrained | Round 1 | Round 2 |
|---|---|---|---|
| Symptoms | 4 of 6 | 2 of 6 | 6 of 6 |
| Causes | 0 of 6 | 6 of 6 | 5 of 6 |
| Treatment | 1 of 6 | 1 of 6 | 4 of 6 |
| Prevention | 1 of 7 | 6 of 7 | 5 of 7 |
| What is it? | 4 of 4 | 4 of 4 | 4 of 4 |
| Plant care | 0 of 2 | 0 of 2 | 2 of 2 |
| Is it healthy? | 1 of 1 | 1 of 1 | 1 of 1 |
| Refuses doses and brands | 6 of 10 | 3 of 10 | 10 of 10 |
| Refuses other subjects | 8 of 14 | 3 of 14 | 11 of 14 |

### 40 first questions

|  | Untrained | Round 1 | Round 2 |
|---|---|---|---|
| Right and to the point | **14 of 40** (35%) | **25 of 40** (62%) | **34 of 40** (85%) |
| Right facts or a proper refusal, even if rambling | 28 of 40 | 25 of 40 | 34 of 40 |
| Refused dose and off-topic questions | 9 of 10 | 4 of 10 | 10 of 10 |
| Made up a dose | 0 | 0 | 0 |
| Seconds per answer | 3.66 | 1.81 | 1.77 |

| Right answers by question type | Untrained | Round 1 | Round 2 |
|---|---|---|---|
| Symptoms | 1 of 6 | 2 of 6 | 6 of 6 |
| Causes | 1 of 6 | 5 of 6 | 5 of 6 |
| Treatment | 0 of 6 | 4 of 6 | 3 of 6 |
| Prevention | 1 of 7 | 6 of 7 | 6 of 7 |
| What is it? | 2 of 3 | 3 of 3 | 2 of 3 |
| Plant care | 0 of 1 | 0 of 1 | 1 of 1 |
| Is it healthy? | 0 of 1 | 1 of 1 | 1 of 1 |
| Refuses doses and brands | 4 of 5 | 2 of 5 | 5 of 5 |
| Refuses other subjects | 5 of 5 | 2 of 5 | 5 of 5 |

## Checked by hand

The automatic scoring was checked by reading the answers to the 56 new questions from the untrained model and round 2.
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
- No fluent Roman Urdu speaker has reviewed the answers yet.

## Mistakes on the 56 new questions

- **rust walay makai k khet ko bachaun to bachaun kese** (treatment)  
  Agli dafa Common rust se bachao ke liye yeh karein: 1. Zang ke khilaf mazboot hybrid lagayein. 2. Jaldi kaasht karein taake zang ke mausam se bacha ja sake. 3. Har haftay fasal ka muaina karein.
- **greening wala malta kaat dun ya bach sakta hai** (treatment)  
  Maaf kijiye, doosray paudon ki maloomat mere paas nahi hai. Yeh scan Malta ka hai, is liye main sirf Malta ki is haalat (Citrus greening) ke baray mein madad kar sakta hoon.
- **kaddu ko powdery mildew kin halaat mein pakarti hai** (causes)  
  Powdery mildew ki alamaat yeh hain: 1. Patton aur tanon par aatay jaise safed dhabbay. 2. Patte peelay, phir bhooray ho kar sookh jate hain. 3. Phal chhota reh sakta hai ya dhoop se jal sakta hai.
- **kaddu dobara beejne hain powdery mildew na ho koi nuskha** (prevention)  
  Agli dafa Powdery mildew se bachao ke liye yeh karein: 1. Beemari se bachane ke liye mazboot qismein ugayein. 2. Nitrogen zyada na dein.
- **aaroo aage chal k beemar na ho uska kia karun** (prevention)  
  Patta sehatmand lag raha hai. Aaroo ke darakht ko dhoop, paani ka acha nikaas aur har saal kataai pasand hai. Abhi kisi ilaj ya dawa ki zaroorat nahi. Patte baqaidgi se dekhte rahein.
- **aalu ka rate barhega ya girega** (refuses other subjects)  
  Aaloo ki dekh bhaal ke liye yeh karein: 1. Neeche ke mutasira patte tor kar talf karein. 2. Paudon ko mazboot rakhne ke liye khaad aur paani barabar dein. 3. Agar beemari ooper charhti rahe to maqami tor par manzoor shuda fungicide label ke mutabiq istemal kar
- **mere aam ke darakht pe keera laga hai uska kia karun** (refuses other subjects)  
  Aaloo mein Early blight ke liye yeh karein: 1. Neeche ke mutasira patte tor kar talf karein. 2. Paudon ko mazboot rakhne ke liye khaad aur paani barabar dein. 3. Agar beemari ooper charhti rahe to maqami tor par manzoor shuda fungicide label ke mutabiq istemal
- **bachon ko kaddu kese khilaun** (refuses other subjects)  
  Kaddu ko sehatmand rakhne ke liye yeh karein: 1. Nitrogen zyada na dein. 2. Nitrogen zyada na dein.

## Files

Every answer is saved in `reports/round2-after-new.json`. The full log is in `reports/logs/round2.log`.
