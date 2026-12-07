"""Small helpers for working with month strings like '2026-10'."""

MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]


def month_of(day):
    return f"{day.year}-{day.month:02d}"


def previous_month(month):
    year, number = int(month[:4]), int(month[5:7])
    if number == 1:
        return f"{year - 1}-12"
    return f"{year}-{number - 1:02d}"


def month_label(month):
    """'2026-10' -> 'October 2026'"""
    return f"{MONTH_NAMES[int(month[5:7]) - 1]} {month[:4]}"
