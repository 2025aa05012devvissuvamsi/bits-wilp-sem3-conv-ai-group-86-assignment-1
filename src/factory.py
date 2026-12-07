"""Builds the whole bot (a ready-to-use DialogueManager). Shared by the Streamlit app, the scripts and the tests."""
from src.config import DB_PATH, INTENTS_PATH, TRANSACTIONS_PATH, get_today
from src.dialogue.dialogue_manager import DialogueManager
from src.memory.store import Memory
from src.nlu.intent_classifier import IntentClassifier, load_examples
from src.tools.budget_tools import load_transactions
from src.tools.router import ToolRouter


def train_classifier(today=None):
    texts, labels = load_examples(INTENTS_PATH)
    return IntentClassifier(today).train(texts, labels)


def build_chatbot(db_path=None, today=None, classifier=None, transactions=None):
    today = today or get_today()
    memory = Memory(db_path or DB_PATH)
    classifier = classifier or train_classifier(today)
    if transactions is None:
        transactions = load_transactions(TRANSACTIONS_PATH)
    router = ToolRouter(transactions, memory, today)
    return DialogueManager(router, memory, classifier, today)
