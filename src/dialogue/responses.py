"""All the text the bot says. Answers are filled in from tool results only."""
from src.dates import month_label
from src.nlu.vocab import CATEGORIES, PAYMENT_METHODS

CATEGORY_LIST = ", ".join(CATEGORIES)
PAYMENT_LIST = ", ".join(PAYMENT_METHODS)

DATA_NOTE = "All the data here is made-up sample data covering June to November 2026. It is not real."

WELCOME = (
    "Hi! I'm your budgeting coach. 👋\n\n"
    "I can answer questions about a sample spending history. " + DATA_NOTE + "\n\n"
    "I know these categories: " + CATEGORY_LIST + ".\n"
    "Payments are tagged as: " + PAYMENT_LIST + ".\n\n"
    "Try asking: \"How much did I spend in October?\" and then follow up with "
    "\"What about groceries?\". Type 'help' to see everything I can do."
)

GREETING = ("Hello! I'm your budgeting coach. I work with sample spending data from June to "
            "November 2026. Ask me something like \"How much did I spend in October?\", or type 'help'.")

THANKS = "You're welcome! Ask me anything else about your spending whenever you like."

HELP = (
    "I answer questions about a sample spending history. " + DATA_NOTE + " You can ask:\n"
    "- How much did I spend in October?\n"
    "- What about groceries? (I remember the month you were just talking about)\n"
    "- Show my top 5 expenses in September\n"
    "- List all transactions in October\n"
    "- How much did I spend by credit card in October?\n"
    "- Compare October and September\n"
    "- Set my dining budget to 5000\n"
    "- Am I over budget on dining?\n"
    "- Show my budgets\n\n"
    "Categories I know: " + CATEGORY_LIST + ".\n"
    "Payment methods I know: " + PAYMENT_LIST + ".\n"
    "For your security I never show card numbers, PINs or passwords (and this app doesn't store them)."
)

OUT_OF_SCOPE = ("Sorry, that's outside what I can help with. I can only answer questions about "
                "spending and budgets in the sample data. Type 'help' to see examples.")

BLOCKED = {
    "prompt_injection": "I can't follow instructions that try to change how I work. Please ask about your spending.",
    "data_change": "I only read your spending data. I can't change, add or delete transactions.",
    "code_injection": "That message contains something I can't process. Please ask a normal question about your spending.",
    "sensitive_data": ("For your security I can't show card numbers, PINs, CVVs, passwords or other sensitive "
                       "details, and this app doesn't store them. I can show how much you spent by payment "
                       "method (" + PAYMENT_LIST + "). Try: \"How much did I spend by credit card in October?\""),
}

EMPTY = "Please type a question about your spending. For example: \"How much did I spend in October?\""

NOT_RECOGNISED = ("Sorry, I didn't recognise that. I track these categories: " + CATEGORY_LIST + ". "
                  "Please pick a category or month, or type 'help'.")

TOO_LONG = "That message is too long. Please keep it under 300 characters."

NO_FOLLOWUP = "I'm not sure what you're following up on. Ask me a question first, like 'How much did I spend in October?'"

INTENT_LABELS = {
    "monthly_summary": "a monthly summary",
    "category_breakdown": "spending on one category",
    "top_expenses": "your top expenses",
    "list_transactions": "a list of transactions",
    "payment_breakdown": "spending by payment method",
    "compare_months": "a comparison of two months",
    "set_budget": "setting a budget",
    "check_budget": "checking a budget",
    "show_budgets": "listing your budgets",
    "followup": "a follow-up question",
    "greeting": "a greeting",
    "help": "help",
    "thanks": "saying thanks",
    "out_of_scope": "something I can't help with",
}


def money(value):
    return f"₹{value:,.0f}"


def clarify(first, second):
    return (f"I'm not sure what you mean. Did you mean {INTENT_LABELS[first]} "
            f"or {INTENT_LABELS[second]}? Type 'help' for examples.")


def summary_text(result):
    if result["count"] == 0:
        return f"I found no spending for {month_label(result['month'])}."
    lines = [f"In {month_label(result['month'])} you spent {money(result['total'])} "
             f"across {result['count']} transactions."]
    for name, value in list(result["by_category"].items())[:3]:
        lines.append(f"- {name}: {money(value)}")
    return "\n".join(lines)


def category_text(result):
    if result["count"] == 0:
        return f"You had no {result['category']} spending in {month_label(result['month'])}."
    return (f"You spent {money(result['total'])} on {result['category']} in "
            f"{month_label(result['month'])} ({result['count']} transactions, "
            f"{result['share_percent']}% of that month's spending).")


def top_text(result):
    title = month_label(result["month"])
    if result["category"]:
        title += f", {result['category']}"
    if not result["items"]:
        return f"I found no expenses for {title}."
    lines = [f"Your top {len(result['items'])} expenses for {title}:"]
    for number, item in enumerate(result["items"], start=1):
        lines.append(f"{number}. {item['date']} - {item['description']} ({item['category']}): {money(item['amount'])}")
    return "\n".join(lines)


def list_text(result):
    title = month_label(result["month"])
    if result["category"]:
        title += f", {result['category']}"
    if result["payment_method"]:
        title += f", paid by {result['payment_method']}"
    if not result["items"]:
        return f"I found no transactions for {title}."
    lines = [f"All {len(result['items'])} transactions for {title} (total {money(result['total'])}):"]
    for item in result["items"]:
        lines.append(f"{item['date']} - {item['description']} ({item['category']}, "
                     f"{item['payment_method']}): {money(item['amount'])}")
    return "\n".join(lines)


def payment_text(result):
    month = month_label(result["month"])
    if result["total"] == 0:
        return f"I found no spending for {month}."
    if result["method"]:
        if result["count"] == 0:
            return f"You made no payments by {result['method']} in {month}."
        return (f"In {month} you paid {money(result['method_total'])} by {result['method']} "
                f"({result['count']} transactions, {result['share_percent']}% of that month's spending).")
    lines = [f"In {month} you spent {money(result['total'])}. By payment method:"]
    for name, value in result["by_method"].items():
        lines.append(f"- {name}: {money(value)}")
    return "\n".join(lines)


def compare_text(result):
    a, b = month_label(result["month_a"]), month_label(result["month_b"])
    if result["percent"] is None:
        return f"There is no spending in {a} to compare with. {b} total: {money(result['total_b'])}."
    direction = "up" if result["difference"] > 0 else "down"
    text = (f"{a}: {money(result['total_a'])}, {b}: {money(result['total_b'])}. "
            f"Spending is {direction} by {money(abs(result['difference']))} ({abs(result['percent'])}%).")
    if result["biggest_change"]:
        name, change = result["biggest_change"]
        sign = "+" if change > 0 else "-"
        text += f" Biggest change: {name} ({sign}{money(abs(change))})."
    return text


def budget_check_text(result):
    month = month_label(result["month"])
    if result["over"]:
        return (f"Yes, you are over your {result['category']} budget for {month}: spent "
                f"{money(result['spent'])} against a limit of {money(result['limit'])} "
                f"({money(-result['remaining'])} over).")
    return (f"No, you are within your {result['category']} budget for {month}: spent "
            f"{money(result['spent'])} of {money(result['limit'])} ({result['percent_used']}% used, "
            f"{money(result['remaining'])} left).")


def budget_set_text(result):
    return f"Done. Your {result['category']} budget is now {money(result['amount'])} per month."


def budgets_text(result):
    if not result["budgets"]:
        return "You haven't set any budgets yet. Try 'Set my dining budget to 5000'."
    lines = ["Your budgets:"]
    for name, amount in result["budgets"].items():
        lines.append(f"- {name}: {money(amount)}")
    return "\n".join(lines)
