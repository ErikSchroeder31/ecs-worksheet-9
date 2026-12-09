# Task 1: AI prompt for dummy data

I used ChatGPT to write the Python generator in `orders.py`. The app uses that generator to create its mock data. No real order records or customer data were used.

> Write a simple Python function called make_orders(today) that generates exactly 500 fictional online-store orders. Create 10 orders per day for the 50 completed calendar days before today, including yesterday. Give each order a unique order ID, a date, one of three regions (North, South, West), one of three categories (Clothing, Electronics, Home), and a revenue between €15 and €250 with two decimal places. Use a fixed random seed so that the demo is repeatable, and return a pandas DataFrame. Do not include names, email addresses, or any real customer data.

The dates move with today's date so the dashboard always has demo data for yesterday. Each row represents one complete order and belongs to one category in this simplified dataset.
