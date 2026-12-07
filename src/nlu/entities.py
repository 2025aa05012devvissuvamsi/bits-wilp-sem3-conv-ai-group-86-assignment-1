"""Finds months, categories and numbers inside a sentence.

Used in two places: the slot extractor (to get the values) and the
preprocessing step (to replace them with placeholder words before the
intent classifier sees the text).
"""
import re
from difflib import get_close_matches

from src.dates import month_of, previous_month
from src.nlu.vocab import CATEGORY_WORDS, MONTH_WORDS, PAYMENT_PATTERNS

ISO_MONTH = re.compile(r"\b(20\d\d)-(\d{1,2})\b")
MONTH_NAME = re.compile(r"\b(" + "|".join(sorted(MONTH_WORDS, key=len, reverse=True)) + r")\b(?:\s+(20\d\d))?")
RELATIVE_MONTH = re.compile(r"\b(last month|previous month|prior month|this month|current month)\b")
NUMBER = re.compile(r"(?:₹|rs\.?|inr)?\s*\d[\d,]*(?:\.\d+)?")

# "may" is also a normal English word, so only treat it as a month in these cases
WORDS_BEFORE_MAY = {"in", "for", "of", "during", "and", "vs", "versus", "than", "to", "with", "from", "about"}


def _overlaps(span, used_spans):
    return any(span[0] < end and start < span[1] for start, end in used_spans)


def _may_is_a_month(text, match):
    if match.group(2):
        return True
    words_before = text[:match.start()].split()
    return bool(words_before) and words_before[-1] in WORDS_BEFORE_MAY


def find_months(text, today):
    """Return a list of (start, end, 'YYYY-MM') for every month mentioned, in order."""
    found = []
    used = []

    for match in ISO_MONTH.finditer(text):
        found.append((match.start(), match.end(), f"{match.group(1)}-{int(match.group(2)):02d}"))
        used.append((match.start(), match.end()))

    for match in MONTH_NAME.finditer(text):
        if _overlaps(match.span(), used):
            continue
        if match.group(1) == "may" and not _may_is_a_month(text, match):
            continue
        number = MONTH_WORDS[match.group(1)]
        if match.group(2):
            year = int(match.group(2))
        else:
            # no year given: use the most recent such month that is not in the future
            year = today.year if number <= today.month else today.year - 1
        found.append((match.start(), match.end(), f"{year}-{number:02d}"))
        used.append(match.span())

    for match in RELATIVE_MONTH.finditer(text):
        current = month_of(today)
        month = current if match.group(1) in ("this month", "current month") else previous_month(current)
        found.append((match.start(), match.end(), month))

    return sorted(found)


def find_categories(text):
    """Return a list of (start, end, category). Close misspellings are accepted."""
    found = []
    for match in re.finditer(r"[a-z]+", text):
        word = match.group()
        if word in CATEGORY_WORDS:
            found.append((match.start(), match.end(), CATEGORY_WORDS[word]))
        elif len(word) >= 5:
            close = get_close_matches(word, CATEGORY_WORDS.keys(), n=1, cutoff=0.82)
            if close:
                found.append((match.start(), match.end(), CATEGORY_WORDS[close[0]]))
    return found


def find_amount(text, today):
    """Return the last number in the text that is not part of a month, or None."""
    blanked = text
    for start, end, _ in find_months(text, today):
        blanked = blanked[:start] + " " * (end - start) + blanked[end:]
    numbers = NUMBER.findall(blanked)
    if not numbers:
        return None
    digits = re.sub(r"[^\d.]", "", numbers[-1])
    try:
        return float(digits)
    except ValueError:
        return None


def find_payment_methods(text):
    """Return a list of (start, end, payment method), e.g. 'credit card' -> Credit Card."""
    found = []
    for pattern, method in PAYMENT_PATTERNS:
        for match in re.finditer(pattern, text):
            found.append((match.start(), match.end(), method))
    return sorted(found)
