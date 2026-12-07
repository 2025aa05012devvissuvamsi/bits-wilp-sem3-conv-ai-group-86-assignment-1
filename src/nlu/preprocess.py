"""Turns a sentence into text the intent classifier can learn from.

Months, categories and numbers are replaced by placeholder words, so
"how much did I spend on food in october" and "...on rent in march"
look the same to the classifier.
"""
import re

from src.config import get_today
from src.nlu.entities import NUMBER, find_categories, find_months, find_payment_methods


def _replace_spans(text, spans, placeholder):
    # go from the end so earlier positions stay valid
    for start, end in sorted(spans, reverse=True):
        text = text[:start] + f" {placeholder} " + text[end:]
    return text


def mask_entities(text, today=None):
    today = today or get_today()
    text = text.lower()
    text = _replace_spans(text, [(s, e) for s, e, _ in find_months(text, today)], "monthtoken")
    text = _replace_spans(text, [(s, e) for s, e, _ in find_payment_methods(text)], "paymenttoken")
    text = _replace_spans(text, [(s, e) for s, e, _ in find_categories(text)], "categorytoken")
    text = NUMBER.sub(" numtoken ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()
