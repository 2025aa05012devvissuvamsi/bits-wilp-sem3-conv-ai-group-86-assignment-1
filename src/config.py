"""Settings read from environment variables (or a .env file)."""
import logging
import os
from datetime import date

from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.environ.get("BUDGET_DB_PATH", "data/budget_memory.db")
TRANSACTIONS_PATH = os.environ.get("TRANSACTIONS_PATH", "data/transactions.csv")
INTENTS_PATH = "data/intents.csv"
LOG_PATH = "logs/chat.log"

MAX_INPUT_LENGTH = 300
CONFIDENCE_THRESHOLD = 0.35
MAX_BUDGET_AMOUNT = 1_000_000


def get_today():
    """Return today's date, or the date set in BUDGET_COACH_TODAY."""
    override = os.environ.get("BUDGET_COACH_TODAY", "").strip()
    if override:
        try:
            return date.fromisoformat(override)
        except ValueError:
            pass
    return date.today()


def get_logger():
    """Logger that writes to logs/chat.log. Safe to call many times."""
    logger = logging.getLogger("budget_coach")
    if not logger.handlers:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
