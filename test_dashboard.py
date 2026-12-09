from datetime import date
import unittest

from streamlit.testing.v1 import AppTest

from orders import dashboard_numbers, make_orders


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 9)
        self.orders = make_orders(self.today)

    def test_exactly_500_reproducible_orders(self):
        self.assertEqual(len(self.orders), 500)
        self.assertEqual(self.orders["order_id"].nunique(), 500)
        self.assertTrue(self.orders.equals(make_orders(self.today)))

    def test_metrics_and_charts_from_filtered_rows(self):
        for region in ("All regions", "North", "South", "West"):
            selected = (
                self.orders if region == "All regions"
                else self.orders[self.orders.region == region]
            )
            expected_yesterday = selected[selected.date == date(2026, 12, 8)]
            expected_period = selected[selected.date >= date(2026, 11, 9)]
            revenue, count, aov, daily, categories = dashboard_numbers(
                self.orders, self.today, region
            )
            self.assertEqual(count, len(expected_yesterday))
            self.assertAlmostEqual(revenue, sum(expected_yesterday.revenue))
            self.assertAlmostEqual(aov, revenue / count)
            self.assertEqual(len(daily), 30)
            self.assertAlmostEqual(daily.sum(), sum(expected_period.revenue))
            self.assertAlmostEqual(categories.sum(), sum(expected_period.revenue))
            for category, amount in categories.items():
                self.assertAlmostEqual(
                    amount, sum(expected_period[expected_period.category == category].revenue)
                )

    def test_empty_filter(self):
        revenue, count, aov, daily, categories = dashboard_numbers(
            self.orders, self.today, "No such region"
        )
        self.assertEqual((revenue, count, aov), (0, 0, None))
        self.assertEqual(daily.sum(), 0)
        self.assertTrue(categories.empty)

    def test_streamlit_filter_reruns_app(self):
        app = AppTest.from_file("app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[1].value, "10")
        self.assertEqual(len(app.get("vega_lite_chart")), 2)
        app.selectbox[0].select("North").run()
        self.assertFalse(app.exception)
        self.assertLess(int(app.metric[1].value), 10)
        self.assertEqual(len(app.get("vega_lite_chart")), 2)


if __name__ == "__main__":
    unittest.main()
