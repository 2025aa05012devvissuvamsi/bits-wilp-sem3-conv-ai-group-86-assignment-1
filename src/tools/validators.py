"""Checks on every tool argument. Anything that fails raises ToolError."""
import re

from src.config import MAX_BUDGET_AMOUNT
from src.dates import month_label, month_of
from src.nlu.vocab import CATEGORIES, PAYMENT_METHODS


class ToolError(Exception):
    """A problem with a tool call. The message is safe to show to the user."""


def check_month(month, today, available_months):
    if not isinstance(month, str) or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise ToolError("That doesn't look like a valid month. Try something like 'October' or '2026-10'.")
    if month > month_of(today):
        raise ToolError(f"{month_label(month)} is in the future, so there is no spending to show.")
    if month not in available_months:
        first, last = month_label(available_months[0]), month_label(available_months[-1])
        raise ToolError(f"I only have data from {first} to {last}, and it's all made-up sample data. "
                        "Please pick a month in that range.")
    return month


def check_category(category):
    if category not in CATEGORIES:
        raise ToolError("I don't know that category. I track: " + ", ".join(CATEGORIES) + ".")
    return category


def check_amount(amount):
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ToolError("The budget amount must be a number.")
    if amount <= 0:
        raise ToolError("The budget amount must be more than zero.")
    if amount > MAX_BUDGET_AMOUNT:
        raise ToolError(f"The budget amount can be at most {MAX_BUDGET_AMOUNT:,}.")
    return float(amount)


def check_top_n(n):
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 20:
        raise ToolError("I can list between 1 and 20 expenses.")
    return n


def check_payment_method(method):
    if method not in PAYMENT_METHODS:
        raise ToolError("I don't know that payment method. I track: " + ", ".join(PAYMENT_METHODS) + ".")
    return method
