"""Conversation-memory tests: follow-ups, pending questions, saved budgets, memory after restart.

Real messages through the whole chatbot, checking what is remembered between turns.
"""
from src.factory import build_chatbot
from tests.conftest import TODAY


def test_s2_followup_uses_remembered_month(bot):
    bot.reply("How much did I spend in October?")
    answer = bot.reply("What about groceries?")
    assert "Groceries" in answer and "October 2026" in answer
    assert bot.trace["args"] == {"category": "Groceries", "month": "2026-10"}
    # a second follow-up changes only the month; the category is remembered too
    answer = bot.reply("and november?")
    assert "Groceries" in answer and "November 2026" in answer


def test_s3_budget_is_saved_and_checked(bot):
    assert "5,000" in bot.reply("Set my dining budget to 5000")
    answer = bot.reply("Am I over budget on dining?")
    assert "over your Dining budget" in answer
    assert bot.trace["tool"] == "check_budget"


def test_memory_after_restart(tmp_path, classifier, transactions):
    path = str(tmp_path / "r.db")
    first = build_chatbot(path, TODAY, classifier, transactions)
    first.reply("Set my groceries budget to 7000")
    first.reply("How much did I spend in October?")
    second = build_chatbot(path, TODAY, classifier, transactions)   # "restart"
    assert "7,000" in second.reply("show my budgets")
    assert "Groceries" in second.reply("what about groceries?")   # month remembered too


def test_missing_value_is_asked_then_completed(bot):
    assert "Which category" in bot.reply("set a budget")
    assert "Which category" in bot.reply("5000")   # amount alone is not enough
    assert "Rent budget is now" in bot.reply("rent 18000")


def test_followup_without_context_asks_for_a_question(bot):
    assert "following up" in bot.reply("what about it?")


def test_unrecognised_answer_keeps_the_question_open(bot):
    bot.reply("set a budget")
    assert "didn't recognise" in bot.reply("zzz")
    assert "Dining budget is now" in bot.reply("dining 4000")


def test_new_command_while_a_question_is_pending_still_works(bot):
    bot.reply("set a budget")
    assert "budgets" in bot.reply("show my budgets")


def test_show_all_uses_the_remembered_month(bot):
    bot.reply("How much did I spend in October?")
    assert "transactions for October 2026" in bot.reply("show all")
    assert "Dining" in bot.reply("list transactions for dining")
