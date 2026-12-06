import json
import unittest
from pathlib import Path

from services.calculator import calculate_order_total
from services.exporter import generate_revenue_report


class CalculatorTests(unittest.TestCase):
    def test_empty_order_costs_zero(self):
        self.assertEqual(calculate_order_total({"items": []}), 0.0)

    def test_no_discount_at_exact_threshold(self):
        order = {"items": [{"price": 2500, "qty": 2}]}
        self.assertEqual(calculate_order_total(order), 6000.0)

    def test_discount_then_vat_above_threshold(self):
        order = {"items": [{"price": 5000.01, "qty": 1}]}
        # 5000.01 × 0.90 × 1.20 = 5400.0108 руб.
        self.assertEqual(calculate_order_total(order), 5400.01)

    def test_negative_price_raises_value_error(self):
        order = {"items": [{"price": 900, "qty": 1}, {"price": -50, "qty": 1}]}
        with self.assertRaises(ValueError):
            calculate_order_total(order)

    def test_promocode_applies_at_inclusive_threshold(self):
        order = {"items": [{"price": 10000, "qty": 1}], "promo": "PROMO2026"}
        # 10000 × (1 − 0.10 − 0.15) × 1.20 = 9000 руб.
        self.assertEqual(calculate_order_total(order), 9000.0)

    def test_promocode_does_not_apply_below_threshold(self):
        order = {"items": [{"price": 9999.99, "qty": 1}], "promo": "PROMO2026"}
        self.assertEqual(calculate_order_total(order), 10799.99)

    def test_unknown_promocode_does_not_apply(self):
        order = {"items": [{"price": 10000, "qty": 1}], "promo": "OTHER"}
        self.assertEqual(calculate_order_total(order), 10800.0)


class RevenueReportTests(unittest.TestCase):
    def test_excludes_canceled_and_pending_orders(self):
        items = [{"price": 1000, "qty": 1}]
        orders = [{"status": status, "items": items} for status in ("canceled", "pending", "completed")]
        self.assertEqual(
            generate_revenue_report(orders),
            {"orders_processed": 1, "total_revenue": 1200.0, "average_check": 1200.0},
        )

    def test_returns_zero_for_empty_input(self):
        self.assertEqual(
            generate_revenue_report([]),
            {"orders_processed": 0, "total_revenue": 0.0, "average_check": 0.0},
        )

    def test_skips_empty_and_negative_price_orders(self):
        orders = [
            {"status": "completed", "items": []},
            {"status": "completed", "items": [{"price": -500, "qty": 1}]},
        ]
        self.assertEqual(
            generate_revenue_report(orders),
            {"orders_processed": 0, "total_revenue": 0.0, "average_check": 0.0},
        )

    def test_report_for_teaching_data(self):
        orders_path = Path(__file__).resolve().parents[1] / "data" / "orders.json"
        with orders_path.open(encoding="utf-8") as data_file:
            orders = json.load(data_file)
        self.assertEqual(
            generate_revenue_report(orders),
            {"orders_processed": 2, "total_revenue": 46980.0, "average_check": 23490.0},
        )
