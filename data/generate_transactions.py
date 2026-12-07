"""Creates data/transactions.csv with made-up spending for Jun-Nov 2026
(date, category, description, amount, payment method).

Nothing here is real. The random seed is fixed so everyone gets the same file.
Run from the project root:  python data/generate_transactions.py
"""
import csv
import random
from datetime import date

random.seed(42)
# payment methods use their own generator so the amounts above never change
payment_random = random.Random(7)
PAYMENT_METHODS = ["Credit Card", "UPI", "Debit Card", "Cash"]
PAYMENT_WEIGHTS = [40, 30, 15, 15]

MONTHS = [(2026, m) for m in range(6, 12)]

# category -> (descriptions, number of purchases per month, min amount, max amount)
SPENDING = {
    "Groceries": (["Big Basket", "Local market", "Supermarket", "Milk and eggs"], (6, 9), 300, 2200),
    "Dining": (["Cafe", "Restaurant dinner", "Lunch with friends", "Food delivery"], (5, 10), 150, 1500),
    "Transport": (["Metro card", "Cab ride", "Fuel", "Auto rickshaw"], (8, 12), 60, 700),
    "Entertainment": (["Movie tickets", "Streaming plan", "Concert", "Game purchase"], (2, 4), 200, 1200),
    "Shopping": (["Clothes", "Headphones", "Shoes", "Home items"], (1, 3), 800, 6000),
    "Health": (["Pharmacy", "Doctor visit", "Gym fee"], (0, 2), 300, 2500),
}


def days_in_month(year, month):
    if month == 12:
        return 31
    return (date(year, month + 1, 1) - date(year, month, 1)).days


def pick_payment_method():
    return payment_random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS)[0]


def make_rows():
    rows = []
    for year, month in MONTHS:
        rows.append((date(year, month, 1), "Rent", "Monthly rent", 18000, pick_payment_method()))
        rows.append((date(year, month, 5), "Utilities", "Electricity bill", random.randint(1800, 2600), pick_payment_method()))
        rows.append((date(year, month, 7), "Utilities", "Internet bill", 999, pick_payment_method()))
        for category, (names, count_range, low, high) in SPENDING.items():
            for _ in range(random.randint(*count_range)):
                day = random.randint(1, days_in_month(year, month))
                amount = random.randint(low, high)
                rows.append((date(year, month, day), category, random.choice(names), amount, pick_payment_method()))
    rows.sort(key=lambda row: row[0])
    return rows


if __name__ == "__main__":
    with open("data/transactions.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "category", "description", "amount", "payment_method"])
        for row in make_rows():
            writer.writerow([row[0].isoformat(), row[1], row[2], row[3], row[4]])
    print("wrote data/transactions.csv")
