import pytest

from src.tools.router import ToolRouter
from src.tools.validators import ToolError
from src.memory.store import Memory
from tests.conftest import TODAY


@pytest.fixture
def router(transactions, tmp_path):
    return ToolRouter(transactions, Memory(str(tmp_path / "t.db")), TODAY)


def test_monthly_summary_matches_pandas(router, transactions):
    result = router.call("monthly_summary", month="2026-10")
    expected = transactions[transactions["month"] == "2026-10"]["amount"].sum()
    assert result["total"] == expected
    assert sum(result["by_category"].values()) == expected


def test_category_spend(router, transactions):
    result = router.call("category_spend", category="Rent", month="2026-10")
    assert result["total"] == 18000 and result["count"] == 1


def test_top_expenses_sorted_and_limited(router):
    items = router.call("top_expenses", month="2026-10", n=3)["items"]
    assert len(items) == 3
    assert items[0]["amount"] >= items[1]["amount"] >= items[2]["amount"]


def test_compare_months_difference(router):
    result = router.call("compare_months", month_a="2026-09", month_b="2026-10")
    assert result["difference"] == result["total_b"] - result["total_a"]


def test_check_budget_needs_a_saved_budget(router):
    with pytest.raises(ToolError):
        router.call("check_budget", category="Dining", month="2026-10")
    router.call("set_budget", category="Dining", amount=100)
    assert router.call("check_budget", category="Dining", month="2026-10")["over"] is True


@pytest.mark.parametrize("month", ["2026-13", "october", "2026-1-1", "'; DROP TABLE x;--", None, 5])
def test_bad_month_rejected(router, month):
    with pytest.raises(ToolError):
        router.call("monthly_summary", month=month)


def test_future_month_and_month_without_data_rejected(router):
    with pytest.raises(ToolError, match="future"):
        router.call("monthly_summary", month="2027-01")
    with pytest.raises(ToolError, match="only have data"):
        router.call("monthly_summary", month="2026-12")


@pytest.mark.parametrize("amount", [0, -5, 10_000_000, "5000", None, True])
def test_bad_budget_amount_rejected(router, amount):
    with pytest.raises(ToolError):
        router.call("set_budget", category="Dining", amount=amount)


def test_unknown_category_and_top_n_rejected(router):
    with pytest.raises(ToolError):
        router.call("category_spend", category="Gambling", month="2026-10")
    with pytest.raises(ToolError):
        router.call("top_expenses", month="2026-10", n=500)


@pytest.mark.parametrize("name", ["delete_transactions", "drop_table", "__import__", "", "MONTHLY_SUMMARY"])
def test_tools_outside_allowlist_refused(router, name):
    with pytest.raises(ToolError):
        router.call(name)


def test_transactions_are_never_changed(router, transactions):
    before = transactions.copy()
    router.call("monthly_summary", month="2026-10")
    router.call("top_expenses", month="2026-10", n=5)
    assert transactions.equals(before)


def test_list_transactions_matches_pandas_and_filters_by_category(router, transactions):
    everything = router.call("list_transactions", month="2026-10")
    expected = transactions[transactions["month"] == "2026-10"]
    assert len(everything["items"]) == len(expected) and everything["total"] == expected["amount"].sum()
    dining = router.call("list_transactions", month="2026-10", category="Dining")
    assert all(item["category"] == "Dining" for item in dining["items"])
    with pytest.raises(ToolError):
        router.call("list_transactions", month="2027-01")


def test_payment_spend_matches_pandas(router, transactions):
    month_rows = transactions[transactions["month"] == "2026-10"]
    result = router.call("payment_spend", month="2026-10", payment_method="Credit Card")
    expected = month_rows[month_rows["payment_method"] == "Credit Card"]["amount"].sum()
    assert result["method_total"] == expected
    assert sum(result["by_method"].values()) == month_rows["amount"].sum()


def test_payment_filter_on_list_and_bad_method_rejected(router):
    items = router.call("list_transactions", month="2026-10", payment_method="Cash")["items"]
    assert items and all(item["payment_method"] == "Cash" for item in items)
    with pytest.raises(ToolError):
        router.call("payment_spend", month="2026-10", payment_method="Bitcoin")


def test_data_holds_no_card_numbers_or_secrets(transactions):
    # the only payment information is the method name, never a number
    assert set(transactions["payment_method"]) == {"Credit Card", "Debit Card", "UPI", "Cash"}
    assert set(transactions.columns) == {"date", "category", "description", "amount", "payment_method", "month"}
