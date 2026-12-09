# Worksheet 9: Task 2 (AI chat)

Use the same GitHub repository and the `main` branch but deploy **`chat_app.py`** as a separate Streamlit app. Task 1 still uses `app.py` and needs no key.

The chat reads `GEMINI_API_KEY` from Streamlit Secrets. Add the real value in the second app's Advanced settings → Secrets. See [Google AI Studio API keys](https://aistudio.google.com/api-keys) and the [Streamlit Secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management). A Gemini consumer subscription is not an API key. Check your Google project's API quota and billing before use. Do not put the key in GitHub or the chat. Restrict who can access the chat app before enabling it so strangers cannot use your API quota.

```toml
GEMINI_API_KEY = "PASTE_YOUR_KEY_IN_STREAMLIT_ONLY"
```

## Demo questions

- What was total revenue last week?
- Show revenue by product category for the last 30 days.
- Show revenue by region for the last 7 days.
- What was Electronics revenue in North yesterday?

The demo contains 50 completed days. “Last week” means the previous Monday through Sunday. The dashboard's dropdown affects the charts and KPIs; the chat uses its own filters stated in each question.

## Explain it in simple English

1. The dashboard displays the same synthetic orders as Task 1.
2. Streamlit keeps the recent messages visible. Each question is interpreted independently.
3. Gemini gets the question and returns a small JSON object with the period, filters and grouping. It does not get the order dataset.
4. Python checks the allowed options, selects rows and adds the actual revenue values. The response is built from that calculation, not from Gemini's guess.
5. The key stays on the server in Streamlit Secrets. The repository excludes local `.streamlit/secrets.toml`, and the app does not show the key or raw API errors.
