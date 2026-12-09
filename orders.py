"""Generate fake store orders for the worksheet."""

from datetime import timedelta
from random import Random

import pandas as pd


def make_orders(today):
    rng = Random(9)
    rows = []
    for days_ago in range(50, 0, -1):
        for _ in range(10):
            rows.append(
                {
                    "order_id": len(rows) + 1,
                    "date": today - timedelta(days=days_ago),
                    "region": rng.choice(["North", "South", "West"]),
                    "category": rng.choice(["Clothing", "Electronics", "Home"]),
                    "revenue": rng.randint(1500, 25000) / 100,
                }
            )
    return pd.DataFrame(rows)


def dashboard_numbers(orders, today, region):
    if region != "All regions":
        orders = orders[orders["region"] == region]

    yesterday = today - timedelta(days=1)
    start = today - timedelta(days=30)
    yesterday_orders = orders[orders["date"] == yesterday]
    revenue = yesterday_orders["revenue"].sum()
    count = len(yesterday_orders)
    aov = revenue / count if count else None

    period = orders[orders["date"].between(start, yesterday)]
    days = pd.date_range(start, yesterday).date
    daily = period.groupby("date")["revenue"].sum().reindex(days, fill_value=0)
    daily.index = pd.to_datetime(daily.index)
    daily.index.name = "Date"
    categories = period.groupby("category")["revenue"].sum().sort_values(ascending=False)
    categories.index.name = "Category"
    return revenue, count, aov, daily, categories
