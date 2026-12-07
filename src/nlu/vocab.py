"""Words the bot knows: spending categories and month names."""

CATEGORIES = ["Groceries", "Dining", "Transport", "Rent", "Utilities",
              "Entertainment", "Shopping", "Health"]

# other words people use for each category
CATEGORY_WORDS = {
    "groceries": "Groceries", "grocery": "Groceries", "vegetables": "Groceries",
    "dining": "Dining", "food": "Dining", "restaurant": "Dining", "restaurants": "Dining",
    "eating": "Dining", "takeout": "Dining", "cafe": "Dining",
    "coffee": "Dining", "snacks": "Dining", "lunch": "Dining", "dinner": "Dining",
    "transport": "Transport", "travel": "Transport", "fuel": "Transport", "petrol": "Transport",
    "cab": "Transport", "commute": "Transport", "transit": "Transport",
    "rent": "Rent",
    "utilities": "Utilities", "utility": "Utilities", "bills": "Utilities", "electricity": "Utilities",
    "internet": "Utilities",
    "entertainment": "Entertainment", "movies": "Entertainment", "movie": "Entertainment",
    "streaming": "Entertainment", "fun": "Entertainment",
    "shopping": "Shopping", "clothes": "Shopping", "gadgets": "Shopping",
    "cosmetics": "Shopping", "makeup": "Shopping", "shoes": "Shopping",
    "health": "Health", "medical": "Health", "medicine": "Health", "pharmacy": "Health",
    "doctor": "Health", "gym": "Health",
}

MONTH_WORDS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sept": 9, "sep": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}

PAYMENT_METHODS = ["Credit Card", "Debit Card", "UPI", "Cash"]

# (pattern, payment method) - checked against lowercase text
PAYMENT_PATTERNS = [
    (r"\bcredit\s*cards?\b", "Credit Card"),
    (r"\bdebit\s*cards?\b", "Debit Card"),
    (r"\b(upi|gpay|google pay|phonepe|paytm)\b", "UPI"),
    (r"\bcash\b", "Cash"),
]
