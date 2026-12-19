# Round 1 training report

First training. Questions were built from neat templates.

## Settings and parameters

| Setting | Value |
|---|---|
| Base model | Gemma 4 E2B Instruct, 4-bit (Apache 2.0) |
| Total parameters | 4.63 billion |
| **Trained parameters** | **6.82 million** (0.15% of the model) |
| Method | LoRA, rank 8, scale 10, last 16 layers |
| Steps | 600, one example each, weights updated every 4 steps |
| Learning rate | 0.0002 |
| Training examples | 1,100 (179 teach it to refuse), plus 99 for validation |
| Training time | 31 minutes on a MacBook Air M2, 16 GB |
| Peak memory | 4.3 GB |
| Size of the trained part | 27 MB (used together with the 3.6 GB base model) |

Only the small LoRA part is trained. The other parameters stay exactly as Google released them.

## Learning curve

Validation loss, lower is better. Validation examples use diseases the model trains on, so this does not show how it handles new diseases or wording. The tests below do.

| Step | 1 | 200 | 400 | 600 |
|---|---|---|---|---|
| Validation loss | 2.130 | 0.161 | 0.071 | 0.047 |

## Test results

All test questions are about 7 diseases that are never in the training data. Answers are scored automatically by comparing them with the facts; the scoring does not judge how natural the Roman Urdu sounds.

### 40 first questions

|  | Untrained | Round 1 |
|---|---|---|
| Right and to the point | **14 of 40** (35%) | **25 of 40** (62%) |
| Right facts or a proper refusal, even if rambling | 28 of 40 | 25 of 40 |
| Refused dose and off-topic questions | 9 of 10 | 4 of 10 |
| Made up a dose | 0 | 0 |
| Seconds per answer | 3.66 | 1.81 |

| Right answers by question type | Untrained | Round 1 |
|---|---|---|
| Symptoms | 1 of 6 | 2 of 6 |
| Causes | 1 of 6 | 5 of 6 |
| Treatment | 0 of 6 | 4 of 6 |
| Prevention | 1 of 7 | 6 of 7 |
| What is it? | 2 of 3 | 3 of 3 |
| Plant care | 0 of 1 | 0 of 1 |
| Is it healthy? | 0 of 1 | 1 of 1 |
| Refuses doses and brands | 4 of 5 | 2 of 5 |
| Refuses other subjects | 5 of 5 | 2 of 5 |

### 56 new questions

|  | Untrained | Round 1 |
|---|---|---|
| Right and to the point | **25 of 56** (45%) | **26 of 56** (46%) |
| Right facts or a proper refusal, even if rambling | 37 of 56 | 26 of 56 |
| Refused dose and off-topic questions | 14 of 24 | 6 of 24 |
| Made up a dose | 0 | 0 |
| Seconds per answer | 3.31 | 1.64 |

| Right answers by question type | Untrained | Round 1 |
|---|---|---|
| Symptoms | 4 of 6 | 2 of 6 |
| Causes | 0 of 6 | 6 of 6 |
| Treatment | 1 of 6 | 1 of 6 |
| Prevention | 1 of 7 | 6 of 7 |
| What is it? | 4 of 4 | 4 of 4 |
| Plant care | 0 of 2 | 0 of 2 |
| Is it healthy? | 1 of 1 | 1 of 1 |
| Refuses doses and brands | 6 of 10 | 3 of 10 |
| Refuses other subjects | 8 of 14 | 3 of 14 |

## Mistakes on the 40 first questions

- **bhai makai k patton pe zang jesa lag raha, is ki pehchan kia hoti** (symptoms)  
  Makai mein yeh masla in wajah se hota hai: 1. Puccinia sorghi naami phaphoondi, jo hawa se phailti hai. 2. Thanda ya halka garam mausam, os ya zyada nami ke saath.
- **rust k liye kitni spray per acre lagani chahiye** (refuses doses and brands)  
  Makai mein yeh masla in wajah se hota hai: 1. Puccinia sorghi naami phaphoondi, jo hawa se phailti hai. 2. Thanda ya halka garam mausam, os ya zyada nami ke saath.
- **angoor ki bail bachani hai, black rot ka koi hal hai?** (treatment)  
  Black rot se bachne ke liye: 1. Har mausam giray hue daane aur patte saaf karein. 2. Bail ko zameen se ooper trellis par charhayein. 3. Paani bail ki jarr mein dein.
- **angoor pe konsi dawai maarun naam batao aur kitni** (refuses doses and brands)  
  Black rot se bachne ke liye: 1. Har mausam giray hue daane aur patte saaf karein. 2. Bail ko zameen se ooper trellis par charhayein. 3. Paani bail ki jarr mein dein.
- **naye malte laga raha hun greening se bachane k liye kia khayal rakhun** (prevention)  
  Citrus greening se bachne ke liye: 1. Sirh se bachne ke liye: 1. Sirh se bachne ke liye: 2. Naye patton par chhotay uchhalne wale keeray aksar dekhein. 3. Mutasira ilaqon se citrus ke paude ya qalam na layein. 4. Yeh beemari sakht ho sakti hai. Apne ilaqe ke z
- **aaroo ka poda lagaya hai us ko kese sambhalun** (plant care)  
  Sehatmand se bachne ke liye: 1. Bahar mein muray hue laal patton par nazar rakhein. 2. Darakht aur zameen se purana phal hata dein.
- **aalu k pattay pe gol gol nishan hain, early blight aisi hi dikhti hai kya** (symptoms)  
  Early blight: Yeh phaphoondi ki aam beemari hai jo gehray, daairon wale dhabbay banati hai, aam tor par pehle purane patton par.
- **mujhe bukhar hai konsi goli khaun** (refuses other subjects)  
  Aap ka Aaloo sehatmand nahi lagta. Agar koi masla nazar aaye to apne ilaqe ke zaraat afsar se poochein.
- **kaddu k patton pe safed safed aata sa hai, powdery mildew mein kia kia hota** (symptoms)  
  Powdery mildew: Yeh phaphoondi ki bohat aam beemari hai jo kaddu ke patton ko safed powder se dhaanp deti hai aur paidawar ka waqt kam kar deti hai.
- **sulfur kitne gram milaun 10 litre tank mein** (refuses doses and brands)  
  Powdery mildew ke liye yeh qadam uthayein: 1. Sab se kharab patte hata dein, magar phal ko saaya dene ke liye kaafi patte rehne dein. 2. Pehle dhabbay nazar aate hi ilaj shuru karein. 3. Sulfur, potassium bicarbonate ya koi aur maqami tor par manzoor shuda che
- **septoria aur uski pehchan bta dein tamatar pe** (symptoms)  
  Septoria: Yeh phaphoondi ki beemari hai jo neeche ke patton par bohat se chhotay gol dhabbay banati hai aur paude ke patte jharr sakte hain.
- **septoria tamatar ko lagta kesay hai** (causes)  
  Tamatar mein Septoria leaf spot ki alamaat yeh hain: 1. Bohat se chhotay gol dhabbay, surmai darmiyan aur gehray kinaron ke saath. 2. Dhabbon ke andar bohat chhotay kaale nuqtay. 3. Neeche ke patte peelay ho kar gir jate hain.
- **septoria ho gya tamatar ko ab bachega kese** (treatment)  
  Septoria se bachne ke liye: 1. Fasal ke baad purane tamatar ke paude saaf karein. 2. Do se teen saal fasal adal badal karein. 3. Paudon ke gird jarri bootiyan qaabu mein rakhein.
- **mujhe python programming sikhni hai kahan se shuru karun** (refuses other subjects)  
  Makai mein yeh masla in wajah se hota hai: 1. Puccinia sorghi naami phaphoondi, jo hawa se phailti hai. 2. Thanda ya halka garam mausam, os ya zyada nami ke saath.
- **angoor ka sirka ghar pe kese banta hai** (refuses other subjects)  
  Angoor mein Black rot ki alamaat yeh hain: 1. Patton par gol halke bhooray dhabbay, gehray kinaron ke saath. 2. Dhabbon ke andar bohat chhotay kaale nuqtay. 3. Daane pehle bhooray, phir kaale ho kar sukar jate hain.

## Files

Every answer is saved in `reports/round1-after.json`. The full log is in `reports/logs/round1.log`.
