"""The only way the chatbot reaches the data. Tools are on a fixed allowlist."""
from src.dates import month_of
from src.nlu.vocab import CATEGORIES
from src.tools import budget_tools
from src.tools.validators import (ToolError, check_amount, check_category, check_month,
                                  check_payment_method, check_top_n)

ALLOWED_TOOLS = ("monthly_summary", "category_spend", "top_expenses",
                 "compare_months", "check_budget", "set_budget", "show_budgets",
                 "list_transactions", "payment_spend")


class ToolRouter:
    def __init__(self, transactions, memory, today):
        self.df = transactions
        self.memory = memory
        self.today = today
        self.available_months = sorted(transactions["month"].unique())

    def latest_month(self):
        """Newest month that has data and is not in the future."""
        valid = [m for m in self.available_months if m <= month_of(self.today)]
        return valid[-1]

    def _month(self, value):
        return check_month(value, self.today, self.available_months)

    def call(self, name, **args):
        if name not in ALLOWED_TOOLS:
            raise ToolError("That action is not available.")

        if name == "monthly_summary":
            return budget_tools.monthly_summary(self.df, self._month(args.get("month")))

        if name == "category_spend":
            category = check_category(args.get("category"))
            return budget_tools.category_spend(self.df, category, self._month(args.get("month")))

        if name == "top_expenses":
            month = self._month(args.get("month"))
            n = check_top_n(args.get("n", 5))
            category = args.get("category")
            if category is not None:
                category = check_category(category)
            return budget_tools.top_expenses(self.df, month, n, category)

        if name == "list_transactions":
            month = self._month(args.get("month"))
            category = args.get("category")
            if category is not None:
                category = check_category(category)
            method = args.get("payment_method")
            if method is not None:
                method = check_payment_method(method)
            return budget_tools.list_transactions(self.df, month, category, method)

        if name == "payment_spend":
            month = self._month(args.get("month"))
            method = args.get("payment_method")
            if method is not None:
                method = check_payment_method(method)
            return budget_tools.payment_spend(self.df, month, method)

        if name == "compare_months":
            month_a = self._month(args.get("month_a"))
            month_b = self._month(args.get("month_b"))
            return budget_tools.compare_months(self.df, month_a, month_b)

        if name == "check_budget":
            category = check_category(args.get("category"))
            month = self._month(args.get("month"))
            limit = self.memory.get_budget(category)
            if limit is None:
                raise ToolError(f"You haven't set a budget for {category} yet.")
            return budget_tools.check_budget(self.df, category, month, limit)

        if name == "set_budget":
            category = check_category(args.get("category"))
            amount = check_amount(args.get("amount"))
            self.memory.set_budget(category, amount)
            return {"category": category, "amount": amount}

        # the only name left in the allowlist is show_budgets
        return {"budgets": self.memory.all_budgets(), "categories": CATEGORIES}
