"""The budget functions. They only read the transactions table (pandas), never change it."""
import pandas as pd


def load_transactions(path):
    df = pd.read_csv(path, parse_dates=["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")
    return df


def monthly_summary(df, month):
    rows = df[df["month"] == month]
    by_category = rows.groupby("category")["amount"].sum().sort_values(ascending=False)
    return {
        "month": month,
        "total": float(rows["amount"].sum()),
        "count": len(rows),
        "by_category": {name: float(value) for name, value in by_category.items()},
    }


def category_spend(df, category, month):
    month_rows = df[df["month"] == month]
    rows = month_rows[month_rows["category"] == category]
    total = float(rows["amount"].sum())
    month_total = float(month_rows["amount"].sum())
    share = round(100 * total / month_total, 1) if month_total else 0.0
    return {"month": month, "category": category, "total": total,
            "count": len(rows), "share_percent": share}


def top_expenses(df, month, n, category=None):
    rows = df[df["month"] == month]
    if category:
        rows = rows[rows["category"] == category]
    rows = rows.sort_values("amount", ascending=False).head(n)
    items = [{"date": row.date.strftime("%d %b"), "description": row.description,
              "category": row.category, "amount": float(row.amount)}
             for row in rows.itertuples()]
    return {"month": month, "category": category, "items": items}


def compare_months(df, month_a, month_b):
    total_a = float(df[df["month"] == month_a]["amount"].sum())
    total_b = float(df[df["month"] == month_b]["amount"].sum())
    by_cat_a = df[df["month"] == month_a].groupby("category")["amount"].sum()
    by_cat_b = df[df["month"] == month_b].groupby("category")["amount"].sum()
    change = by_cat_b.sub(by_cat_a, fill_value=0).sort_values(key=abs, ascending=False)
    percent = round(100 * (total_b - total_a) / total_a, 1) if total_a else None
    return {
        "month_a": month_a, "month_b": month_b,
        "total_a": total_a, "total_b": total_b,
        "difference": total_b - total_a, "percent": percent,
        "biggest_change": (change.index[0], float(change.iloc[0])) if len(change) else None,
    }


def check_budget(df, category, month, limit):
    spent = category_spend(df, category, month)["total"]
    return {
        "category": category, "month": month, "spent": spent, "limit": limit,
        "remaining": limit - spent, "over": spent > limit,
        "percent_used": round(100 * spent / limit, 1),
    }


def list_transactions(df, month, category=None, payment_method=None):
    rows = df[df["month"] == month]
    if category:
        rows = rows[rows["category"] == category]
    if payment_method:
        rows = rows[rows["payment_method"] == payment_method]
    rows = rows.sort_values("date")
    items = [{"date": row.date.strftime("%d %b"), "description": row.description,
              "category": row.category, "payment_method": row.payment_method,
              "amount": float(row.amount)}
             for row in rows.itertuples()]
    return {"month": month, "category": category, "payment_method": payment_method,
            "items": items, "total": float(rows["amount"].sum())}


def payment_spend(df, month, method=None):
    rows = df[df["month"] == month]
    total = float(rows["amount"].sum())
    by_method = rows.groupby("payment_method")["amount"].sum().sort_values(ascending=False)
    result = {"month": month, "method": method, "total": total,
              "by_method": {name: float(value) for name, value in by_method.items()}}
    if method:
        method_rows = rows[rows["payment_method"] == method]
        method_total = float(method_rows["amount"].sum())
        result.update(method_total=method_total, count=len(method_rows),
                      share_percent=round(100 * method_total / total, 1) if total else 0.0)
    return result
