"""Slot extraction: pulls the values a tool needs out of the user's sentence."""
import re
from dataclasses import dataclass, field

from src.nlu.entities import find_amount, find_categories, find_months, find_payment_methods
from src.nlu.vocab import NUMBER_WORDS

_count = r"(\d+|" + "|".join(NUMBER_WORDS) + r")"
TOP_N_PATTERNS = [
    re.compile(r"\btop\s+" + _count + r"\b"),
    re.compile(r"\b" + _count + r"\s+(?:biggest|largest|highest|top|most expensive)\b"),
]


@dataclass
class Slots:
    months: list = field(default_factory=list)   # e.g. ['2026-10', '2026-09']
    category: str = None
    payment_method: str = None
    amount: float = None
    top_n: int = None

    def any_found(self):
        return bool(self.months or self.category or self.payment_method
                    or self.amount is not None or self.top_n)


def _find_top_n(text):
    for pattern in TOP_N_PATTERNS:
        match = pattern.search(text)
        if match:
            value = match.group(1)
            return int(value) if value.isdigit() else NUMBER_WORDS[value]
    return None


def extract_slots(text, today):
    text = text.lower()
    categories = find_categories(text)
    payments = find_payment_methods(text)
    return Slots(
        months=[month for _, _, month in find_months(text, today)],
        category=categories[0][2] if categories else None,
        payment_method=payments[0][2] if payments else None,
        amount=find_amount(text, today),
        top_n=_find_top_n(text),
    )
