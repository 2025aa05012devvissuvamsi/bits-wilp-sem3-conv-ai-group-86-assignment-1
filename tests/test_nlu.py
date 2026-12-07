from datetime import date

from src.nlu.entities import find_categories
from src.nlu.intent_classifier import IntentClassifier, load_examples
from src.nlu.slots import extract_slots
from src.config import INTENTS_PATH
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

TODAY = date(2026, 12, 5)


def test_month_names_and_iso():
    assert extract_slots("spend in october", TODAY).months == ["2026-10"]
    assert extract_slots("spend in 2026-09", TODAY).months == ["2026-09"]
    assert extract_slots("compare oct and sep", TODAY).months == ["2026-09", "2026-10"] or \
        extract_slots("compare oct and sep", TODAY).months == ["2026-10", "2026-09"]


def test_relative_months():
    assert extract_slots("last month", TODAY).months == ["2026-11"]
    assert extract_slots("this month", TODAY).months == ["2026-12"]


def test_month_without_year_is_never_in_the_future():
    # today is December 2026, so "march" must mean March 2026
    assert extract_slots("in march", TODAY).months == ["2026-03"]


def test_may_the_verb_is_not_a_month():
    assert extract_slots("may I see my budget", TODAY).months == []
    assert extract_slots("spending in may", TODAY).months == ["2026-05"]


def test_category_synonym_and_typo():
    assert extract_slots("food costs", TODAY).category == "Dining"
    assert extract_slots("how much on grocries", TODAY).category == "Groceries"
    assert find_categories("nothing here") == []


def test_amount_and_top_n():
    assert extract_slots("set budget to rs 5,000", TODAY).amount == 5000
    assert extract_slots("spend in 2026-10", TODAY).amount is None   # month digits are not an amount
    assert extract_slots("top 3 expenses", TODAY).top_n == 3
    assert extract_slots("top five expenses", TODAY).top_n == 5


def test_intent_accuracy_on_held_out_sentences():
    texts, labels = load_examples(INTENTS_PATH)
    train_x, test_x, train_y, test_y = train_test_split(
        texts, labels, test_size=0.2, random_state=1, stratify=labels)
    model = IntentClassifier(TODAY).train(train_x, train_y)
    predicted = [model.predict(t)[0] for t in test_x]
    assert accuracy_score(test_y, predicted) >= 0.8


def test_payment_method_slot():
    assert extract_slots("by credit card in october", TODAY).payment_method == "Credit Card"
    assert extract_slots("paid in cash", TODAY).payment_method == "Cash"
    assert extract_slots("via gpay", TODAY).payment_method == "UPI"
    assert extract_slots("debit card spending", TODAY).payment_method == "Debit Card"
    assert extract_slots("how much did I spend", TODAY).payment_method is None
