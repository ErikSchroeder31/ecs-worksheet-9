# Worksheet 9: Task 1

A Streamlit dashboard for a store manager using 500 fictional orders. No API key is needed.

## Run locally

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Deploy with Streamlit Community Cloud

Select `ErikSchroeder31/ecs-worksheet-9`, branch `main`, and main file `app.py`. Set the app's visibility as needed for submission. If using a private app, make sure the person grading it can open it. There are no secrets to enter for Task 1.

## Explain it in simple English

- `orders.py`: I create 10 fake orders per day for 50 days. Each row is one order. The random seed makes the demo repeatable. Dates are relative to today.
- `app.py`: the dropdown chooses one region or all regions. The same filtered data feeds all three metrics and both charts.
- The three cards use yesterday only. Revenue is the sum of order values. Orders is the number of rows. Average order value is revenue divided by the number of orders. If there are no orders, the average is not available.
- The line chart groups orders by day for the last 30 completed days. It shows zero on days with no orders. The bar chart groups the same period by product category.
- [AI prompt for dummy data](TEST-DATA-PROMPT.md)

## Run the checks

    python -m unittest -v
