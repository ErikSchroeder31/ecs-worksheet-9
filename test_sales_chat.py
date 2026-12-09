import io
import json
import unittest
from datetime import date
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from orders import make_orders
from sales_chat import answer_from_orders, interpret


def filters(**updates):
    return {"period": "last_n_days", "days": 30, "group": "none",
            "region": "all", "category": "all"} | updates


class ChatTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 9)
        self.orders = make_orders(self.today)

    def test_calendar_week_and_regions(self):
        result = answer_from_orders(
            self.orders, self.today, filters(period="previous_week", group="region")
        )
        self.assertIn("30 Nov 2026 to 06 Dec 2026", result)
        sample = self.orders[self.orders.date.between(date(2026, 11, 30), date(2026, 12, 6))]
        for region in ("North", "South", "West"):
            expected = sum(sample[sample.region == region].revenue)
            self.assertIn(f"- {region}: €{expected:,.2f}", result)

    def test_last_30_days_and_categories(self):
        result = answer_from_orders(self.orders, self.today, filters(group="category", region="North"))
        self.assertIn("09 Nov 2026 to 08 Dec 2026", result)
        sample = self.orders[(self.orders.date >= date(2026, 11, 9)) & (self.orders.region == "North")]
        for category in ("Clothing", "Electronics", "Home"):
            expected = sum(sample[sample.category == category].revenue)
            self.assertIn(f"- {category}: €{expected:,.2f}", result)

    def test_yesterday_and_scope_guard(self):
        result = answer_from_orders(self.orders, self.today, filters(days=1, category="Home"))
        sample = self.orders[(self.orders.date == date(2026, 12, 8)) & (self.orders.category == "Home")]
        self.assertIn(f"€{sum(sample.revenue):,.2f}", result)
        self.assertIn("1–50 days", answer_from_orders(self.orders, self.today, filters(days=51)))
        with self.assertRaises(ValueError):
            answer_from_orders(self.orders, self.today, filters(group="unknown"))

    def test_api_contract_without_live_key(self):
        expected = filters(group="category")
        response = {"candidates": [{"content": {"parts": [{"text": json.dumps(expected)}]}}]}
        with patch("sales_chat.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as call:
            self.assertEqual(interpret("Revenue by category", "dummy-test-key"), expected)
            request = call.call_args.args[0]
            self.assertEqual(request.headers["X-goog-api-key"], "dummy-test-key")
            self.assertNotIn("dummy-test-key", request.full_url)
            self.assertNotIn("dummy-test-key", request.data.decode())

    def test_chat_app_keeps_dashboard_without_a_key(self):
        app = AppTest.from_file("chat_app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 3)
        self.assertEqual(len(app.get("vega_lite_chart")), 2)
        self.assertIn("Streamlit Secrets", app.info[0].value)

    def test_chat_interaction_with_mocked_model(self):
        app = AppTest.from_file("chat_app.py")
        app.secrets["GEMINI_API_KEY"] = "dummy-test-key"
        with patch("sales_chat.interpret", return_value=filters(group="category")):
            app.run()
            app.chat_input[0].set_value("Revenue by category last 30 days").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_message), 2)
        self.assertIn("total revenue", app.chat_message[1].markdown[0].value)


if __name__ == "__main__":
    unittest.main()
