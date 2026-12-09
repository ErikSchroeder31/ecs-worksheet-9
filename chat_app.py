"""Worksheet 9, Task 2: dashboard plus an AI sales assistant."""

from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.error import HTTPError, URLError

import streamlit as st

from orders import dashboard_numbers, make_orders
from sales_chat import answer_from_orders, interpret


st.set_page_config(page_title="Store KPI Dashboard + AI Assistant")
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


st.divider()
st.subheader("AI Sales Assistant")
st.caption("Example: “Show the last 30 days by category” or “What was revenue last week by region?”")
st.caption("Questions are sent to Gemini. Do not enter personal information or secrets.")

try:
    api_key = st.secrets.get("GEMINI_API_KEY")
except FileNotFoundError:
    api_key = None

if not api_key:
    st.info("The dashboard works. To enable the chat, set GEMINI_API_KEY in Streamlit Secrets.")
else:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for role, message in st.session_state.messages:
        with st.chat_message(role):
            if role == "assistant":
                st.markdown(message)
            else:
                st.text(message)

    question = st.chat_input("Ask about revenue", max_chars=250)
    if question and question.strip():
        with st.chat_message("user"):
            st.text(question)
        with st.chat_message("assistant"), st.spinner("Checking demo revenue…"):
            try:
                filters = interpret(question, api_key)
                answer = answer_from_orders(orders, today, filters)
            except HTTPError as error:
                if error.code == 429:
                    answer = "Gemini's API limit was reached. Please try again later."
                elif error.code in (401, 403):
                    answer = "Gemini rejected the key or its permissions. Check Streamlit Secrets."
                else:
                    answer = "Gemini could not complete the request. Check the API setup or retry."
            except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
                answer = "I couldn't read that request. Try a short question about demo revenue."
            st.markdown(answer)
        st.session_state.messages.extend([("user", question), ("assistant", answer)])
        st.session_state.messages = st.session_state.messages[-12:]
