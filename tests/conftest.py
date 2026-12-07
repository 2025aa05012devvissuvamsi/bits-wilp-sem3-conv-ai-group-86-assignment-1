from datetime import date

import pytest

from src.config import TRANSACTIONS_PATH
from src.factory import build_chatbot, train_classifier
from src.tools.budget_tools import load_transactions

TODAY = date(2026, 12, 5)


@pytest.fixture(scope="session")
def classifier():
    return train_classifier(TODAY)


@pytest.fixture(scope="session")
def transactions():
    return load_transactions(TRANSACTIONS_PATH)


@pytest.fixture
def bot(tmp_path, classifier, transactions):
    """A fresh chatbot with its own empty database for every test."""
    return build_chatbot(db_path=str(tmp_path / "test.db"), today=TODAY,
                         classifier=classifier, transactions=transactions)
