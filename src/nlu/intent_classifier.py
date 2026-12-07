"""Intent classifier: TF-IDF features + logistic regression (scikit-learn).

The model is trained from data/intents.csv every time the app starts.
It takes under a second, and this way no pickle file is ever loaded.
"""
import csv

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from src.nlu.preprocess import mask_entities


def load_examples(path):
    texts, labels = [], []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["text"])
            labels.append(row["intent"])
    return texts, labels


class IntentClassifier:
    def __init__(self, today=None):
        self.today = today
        self.model = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2)),
            LogisticRegression(C=10, max_iter=1000),
        )

    def _prepare(self, texts):
        return [mask_entities(text, self.today) for text in texts]

    def train(self, texts, labels):
        self.model.fit(self._prepare(texts), labels)
        return self

    def predict(self, text):
        """Return (best_intent, confidence, [two most likely intents])."""
        probabilities = self.model.predict_proba(self._prepare([text]))[0]
        ranked = sorted(zip(self.model.classes_, probabilities), key=lambda pair: -pair[1])
        best_intent, best_score = ranked[0]
        return str(best_intent), float(best_score), [str(name) for name, _ in ranked[:2]]
