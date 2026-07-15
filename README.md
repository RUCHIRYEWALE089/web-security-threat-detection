# AI-Based Web Security Threat Detection and Classification System
### Basic Implementation (LSTM + GRU)

This is a working **basic implementation** of the project described in your seminar
slides: an AI system that classifies a web request/URL/input as **Normal** or one
of 5 attack types — **SQLi, XSS, Phishing, CSRF, DDoS** — using a hybrid
**LSTM + GRU** deep learning model built with **TensorFlow/Keras**, served through
a **Flask** backend with an **HTML/CSS/JS** frontend.

> **Note on the dataset:** Real attack traffic datasets (CSIC 2010, ISCX, Kaggle
> malicious-URL sets, etc.) are large and need to be downloaded separately.
> To make this a self-contained, runnable demo, `generate_dataset.py` creates a
> synthetic but pattern-realistic dataset (SQLi/XSS payloads, phishing-style
> domains, CSRF snippets, DDoS traffic descriptions, normal URLs). Swap in a real
> dataset later for your final/research version — the model code doesn't change.

---

## 1. Project Structure

```
webthreat/
├── generate_dataset.py     # creates dataset.csv (synthetic, 6 classes)
├── train_model.py          # trains the hybrid LSTM+GRU model
├── app.py                  # Flask backend (loads model, serves predictions)
├── requirements.txt
├── model/                  # created after training: model + tokenizer + labels
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

---

## 2. Prerequisites

- Python 3.9 – 3.12
- pip

---

## 3. Step-by-Step: How to Run

### Step 1 — Open a terminal in the project folder
```bash
cd webthreat
```

### Step 2 — Create a virtual environment (recommended)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Generate the training dataset
```bash
python generate_dataset.py
```
This creates `dataset.csv` with 2,400 labeled samples (400 per class:
Normal, SQLi, XSS, Phishing, CSRF, DDoS).

### Step 5 — Train the LSTM + GRU model
```bash
python train_model.py
```
This trains a character-level hybrid model (Bidirectional LSTM → GRU → Dense)
and saves three files into `model/`:
- `threat_model.keras` — the trained model
- `tokenizer.pickle` — the character tokenizer
- `label_encoder.pickle` — maps class index → label name
- `config.json` — model input settings

Training takes ~2–3 minutes on CPU. You'll see a classification report printed
at the end showing precision/recall/F1 per class.

### Step 6 — Run the Flask web app
```bash
python app.py
```
You should see:
```
* Running on http://127.0.0.1:5000
```

### Step 7 — Open the website
Go to **http://127.0.0.1:5000** in your browser.

- Type or paste a URL / request string into the box (or click one of the
  example chips: Normal, SQLi, XSS, Phishing, DDoS).
- Click **Analyze Request**.
- The system returns the predicted class, confidence %, a short description,
  and a full probability breakdown across all 6 classes — this is your
  "Basic Implementation" screenshot for slides 19–21.

---

## 4. Example Inputs to Try

| Type | Example |
|---|---|
| Normal | `http://shop.com/search?q=laptop&sort=price` |
| SQLi | `http://example.com/login?id=admin' OR '1'='1` |
| XSS | `http://example.com/comment?msg=<script>alert('xss')</script>` |
| Phishing | `http://paypa1-secure.com/verify?redirect=true` |
| CSRF | `<form action='http://target.com/transfer' method='POST'>...` |
| DDoS | `SYN flood detected: 12000 packets/sec to port 80` |

> Tip: keep inputs in the same *style* as the examples above (URL-embedded
> payloads, or short traffic-description strings for DDoS) since that's the
> distribution the demo model was trained on.

---

## 5. How It Maps to Your Slides

- **Technology Used (Slide 16):** HTML/CSS/JS frontend, Python + Flask backend,
  TensorFlow + Keras + LSTM + GRU — all present in this implementation.
- **Algorithm Used (Slide 17):** `train_model.py` builds a hybrid model —
  `Bidirectional(LSTM)` layer followed by a `GRU` layer — exactly the
  "Why LSTM + GRU" combination described.
- **Proposed Modules (Slide 11):** Data Collection → `generate_dataset.py`;
  Preprocessing/Feature Extraction → character tokenization + padding in
  `train_model.py`; Model Training → LSTM+GRU; Detection/Classification →
  `app.py` `/predict` route; Alert/Response → the "malicious" badge + threat
  description shown on the frontend.
- **Basic Implementation / Results (Slides 19–24):** run the app, take
  screenshots of the home page, a Normal result, and a couple of attack-type
  results, and paste those into your slides along with the printed
  classification report from Step 5.

---

## 6. Next Steps for Your Final Report

- Replace `generate_dataset.py`'s synthetic data with a real dataset
  (e.g., CSIC 2010 HTTP dataset, Kaggle "Malicious URLs" dataset).
- Add more attack sub-types or a binary Normal/Malicious mode if your
  rubric specifically wants that framing.
- Log predictions to a file/DB for the "Alert Generation" module.
- Add accuracy/F1/precision/recall graphs (matplotlib) for the
  Performance Metrics slide.
