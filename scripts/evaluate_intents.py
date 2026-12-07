"""Measures how well the intent classifier works on sentences it did not train on.

Run from the project root:  python scripts/evaluate_intents.py
Writes evidence/intent_accuracy.txt
"""
import os
import sys
from datetime import date

from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.getcwd())
from src.config import INTENTS_PATH  # noqa: E402
from src.nlu.intent_classifier import IntentClassifier, load_examples  # noqa: E402

texts, labels = load_examples(INTENTS_PATH)
train_x, test_x, train_y, test_y = train_test_split(texts, labels, test_size=0.2, random_state=1, stratify=labels)
model = IntentClassifier(date(2026, 12, 5)).train(train_x, train_y)
predicted = [model.predict(text)[0] for text in test_x]

report = [f"Training sentences: {len(train_x)}, held-out test sentences: {len(test_x)}",
          f"Accuracy on held-out sentences: {accuracy_score(test_y, predicted):.2%}", "",
          classification_report(test_y, predicted, zero_division=0), "Misclassified sentences:"]
wrong = [(t, a, p) for t, a, p in zip(test_x, test_y, predicted) if a != p]
report += [f"  {t!r}: expected {a}, got {p}" for t, a, p in wrong] or ["  none"]

os.makedirs("evidence", exist_ok=True)
with open("evidence/intent_accuracy.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report))
print("\n".join(report))
