import pytest

from src.memory.store import Memory


def test_budget_survives_restart(tmp_path):
    path = str(tmp_path / "m.db")
    Memory(path).set_budget("Dining", 5000)
    assert Memory(path).get_budget("Dining") == 5000   # new object = like restarting the app


def test_budget_can_be_updated(tmp_path):
    memory = Memory(str(tmp_path / "m.db"))
    memory.set_budget("Dining", 5000)
    memory.set_budget("Dining", 6000)
    assert memory.all_budgets() == {"Dining": 6000}


def test_context_set_get_clear(tmp_path):
    memory = Memory(str(tmp_path / "m.db"))
    memory.set_context("month", "2026-10")
    assert memory.get_context("month") == "2026-10"
    memory.set_context("month", None)
    assert memory.get_context("month") is None
    memory.set_context("category", "Rent")
    memory.clear_context()
    assert memory.all_context() == {}


def test_unknown_keys_and_categories_refused(tmp_path):
    memory = Memory(str(tmp_path / "m.db"))
    with pytest.raises(ValueError):
        memory.set_context("password", "x")
    with pytest.raises(ValueError):
        memory.set_budget("x'); DROP TABLE budgets;--", 5)


def test_sql_text_is_stored_as_plain_text(tmp_path):
    memory = Memory(str(tmp_path / "m.db"))
    memory.set_context("month", "2026-10'; DROP TABLE budgets;--")
    memory.set_budget("Rent", 1)   # the table still exists and works
    assert memory.get_budget("Rent") == 1
