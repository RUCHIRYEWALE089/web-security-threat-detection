"""
train_model.py
---------------
Trains a hybrid LSTM + GRU deep learning model (character-level) to classify
a web request / URL / input string into one of:
    Normal, SQLi, XSS, Phishing, CSRF, DDoS

This matches the "Technology Used" slide: Python, TensorFlow, Keras, LSTM, GRU.

Run:
    python generate_dataset.py
    python train_model.py
"""

import json
import pickle
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, GRU, Dense, Dropout, Bidirectional
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report

MAX_LEN = 120          # max characters considered per request
VOCAB_SIZE = 90         # approx number of distinct characters
EMBED_DIM = 32
EPOCHS = 20
BATCH_SIZE = 32

tf.random.set_seed(42)
np.random.seed(42)


def load_data(path="dataset.csv"):
    df = pd.read_csv(path)
    return df["request"].astype(str).tolist(), df["label"].tolist()


def main():
    texts, labels = load_data()

    # ---- Label encoding ----
    le = LabelEncoder()
    y = le.fit_transform(labels)
    y_cat = to_categorical(y)
    num_classes = len(le.classes_)
    print("Classes:", list(le.classes_))

    # ---- Character-level tokenization ----
    tokenizer = Tokenizer(char_level=True, num_words=VOCAB_SIZE, oov_token="<OOV>")
    tokenizer.fit_on_texts(texts)
    sequences = tokenizer.texts_to_sequences(texts)
    X = pad_sequences(sequences, maxlen=MAX_LEN, padding="post", truncating="post")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_cat, test_size=0.2, random_state=42, stratify=y
    )

    # ---- Hybrid LSTM + GRU model ----
    model = Sequential([
        Embedding(input_dim=VOCAB_SIZE + 1, output_dim=EMBED_DIM, input_length=MAX_LEN),
        Bidirectional(LSTM(64, return_sequences=True)),
        GRU(32),
        Dropout(0.3),
        Dense(32, activation="relu"),
        Dense(num_classes, activation="softmax"),
    ])

    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    model.summary()

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        verbose=2,
    )

    # ---- Evaluation ----
    y_pred = model.predict(X_test).argmax(axis=1)
    y_true = y_test.argmax(axis=1)
    print("\nClassification Report:\n")
    print(classification_report(y_true, y_pred, target_names=le.classes_))

    # ---- Save artifacts ----
    model.save("model/threat_model.keras")

    with open("model/tokenizer.pickle", "wb") as f:
        pickle.dump(tokenizer, f)

    with open("model/label_encoder.pickle", "wb") as f:
        pickle.dump(le, f)

    with open("model/config.json", "w") as f:
        json.dump({"max_len": MAX_LEN, "vocab_size": VOCAB_SIZE}, f)

    print("\nSaved model + tokenizer + label encoder to ./model/")


if __name__ == "__main__":
    main()
