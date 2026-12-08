"""Memory (L5). Two kinds are kept in SQLite:

- budgets: the limit the user set for each category (stays after a restart)
- context: what the conversation is about right now (month, category,
  last intent, pending intent) so follow-up questions work
All SQL uses ? placeholders, so user text can never change a query.
"""
import os
import sqlite3
from contextlib import closing

from src.nlu.vocab import CATEGORIES

CONTEXT_KEYS = ("month", "category", "last_intent", "pending_intent")


class Memory:
    def __init__(self, db_path):
        self.db_path = db_path
        folder = os.path.dirname(db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._run("CREATE TABLE IF NOT EXISTS budgets (category TEXT PRIMARY KEY, amount REAL NOT NULL)")
        self._run("CREATE TABLE IF NOT EXISTS context (key TEXT PRIMARY KEY, value TEXT NOT NULL)")

    def _run(self, sql, params=()):
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                return conn.execute(sql, params).fetchall()

    # budgets
    def set_budget(self, category, amount):
        if category not in CATEGORIES:
            raise ValueError("unknown category")
        self._run("INSERT OR REPLACE INTO budgets (category, amount) VALUES (?, ?)", (category, amount))

    def get_budget(self, category):
        rows = self._run("SELECT amount FROM budgets WHERE category = ?", (category,))
        return rows[0][0] if rows else None

    def all_budgets(self):
        return dict(self._run("SELECT category, amount FROM budgets ORDER BY category"))

    # conversation context
    def set_context(self, key, value):
        if key not in CONTEXT_KEYS:
            raise ValueError("unknown context key")
        if value is None:
            self._run("DELETE FROM context WHERE key = ?", (key,))
        else:
            self._run("INSERT OR REPLACE INTO context (key, value) VALUES (?, ?)", (key, value))

    def get_context(self, key):
        rows = self._run("SELECT value FROM context WHERE key = ?", (key,))
        return rows[0][0] if rows else None

    def all_context(self):
        return dict(self._run("SELECT key, value FROM context"))

    def clear_context(self):
        self._run("DELETE FROM context")
