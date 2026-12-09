"""Worksheet 9, Task 1: a small KPI dashboard."""

from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from orders import dashboard_numbers, make_orders


st.set_page_config(page_title="Store KPI Dashboard")
st.title("Store KPI Dashboard")
st.caption("Demo data: 500 fictional orders. All revenue figures are in euros.")

today = datetime.now(ZoneInfo("Europe/Berlin")).date()
orders = make_orders(today)
regions = ["All regions", *sorted(orders["region"].unique())]
region = st.selectbox("Region", regions)

revenue, count, aov, daily, categories = dashboard_numbers(orders, today, region)

st.subheader("Yesterday")
sales_card, count_card, aov_card = st.columns(3)
sales_card.metric("Total revenue", f"€{revenue:,.2f}")
count_card.metric("Orders", str(count))
aov_card.metric("Average order value", f"€{aov:,.2f}" if aov is not None else "N/A")

st.subheader("Daily revenue: last 30 completed days")
st.line_chart(daily, y_label="Revenue (€)")

st.subheader("Revenue by product category: last 30 completed days")
st.bar_chart(categories, y_label="Revenue (€)")
