"""
app.py
------
Flask backend for the AI-based Web Security Threat Detection and
Classification System (basic implementation).

Loads the trained hybrid LSTM+GRU model and exposes:
  GET  /            -> frontend UI
  POST /predict      -> {"input": "<url or request string>"} -> classification
"""

import json
import pickle
from pathlib import Path

from flask import Flask, render_template, request, jsonify
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"

app = Flask(__name__)

# ---- Load model + preprocessing artifacts once at startup ----
model = load_model(MODEL_DIR / "threat_model.keras")

with open(MODEL_DIR / "tokenizer.pickle", "rb") as f:
    tokenizer = pickle.load(f)

with open(MODEL_DIR / "label_encoder.pickle", "rb") as f:
    label_encoder = pickle.load(f)

with open(MODEL_DIR / "config.json") as f:
    config = json.load(f)

MAX_LEN = config["max_len"]

THREAT_INFO = {
    "Normal": "No malicious pattern detected. Request looks safe.",
    "SQLi": "SQL Injection pattern detected — attacker may be trying to manipulate the database.",
    "XSS": "Cross-Site Scripting pattern detected — attacker may be injecting malicious scripts.",
    "Phishing": "Phishing indicators detected — this looks like a fake/deceptive login or verification link.",
    "CSRF": "Cross-Site Request Forgery pattern detected — a forged request acting on behalf of a user.",
    "DDoS": "Traffic pattern consistent with a Denial-of-Service / flood attack.",
}


def predict(text: str):
    seq = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(seq, maxlen=MAX_LEN, padding="post", truncating="post")
    probs = model.predict(padded, verbose=0)[0]
    classes = label_encoder.classes_
    ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)
    top_label, top_conf = ranked[0]
    return {
        "label": top_label,
        "confidence": round(float(top_conf) * 100, 2),
        "is_malicious": top_label != "Normal",
        "description": THREAT_INFO.get(top_label, ""),
        "all_scores": [{"label": c, "score": round(float(p) * 100, 2)} for c, p in ranked],
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict_route():
    data = request.get_json(force=True)
    text = (data.get("input") or "").strip()
    if not text:
        return jsonify({"error": "Please enter a URL or request string."}), 400
    result = predict(text)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False)
