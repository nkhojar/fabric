import runpy
import unittest
from pathlib import Path


NOTEBOOK = Path(__file__).resolve().parents[1] / "fabric" / "SyntheticSales.Notebook" / "notebook-content.py"
SALES = runpy.run_path(str(NOTEBOOK))
summarize_sales = SALES["summarize_sales"]


class SalesTests(unittest.TestCase):
    def test_synthetic_totals(self):
        self.assertEqual(
            summarize_sales(SALES["demo_rows"](), strict=True),
            {"North": "225.00", "South": "150.00"},
        )

    def test_duplicate_order_is_rejected(self):
        rows = SALES["demo_rows"]()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize_sales(rows + [rows[0]], strict=True)

    def test_notebook_configuration_rejects_bad_orders(self):
        rows = SALES["demo_rows"]()
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            summarize_sales(rows + [rows[0]], strict=SALES["STRICT_VALIDATION"])

    def test_invalid_quantity_is_rejected(self):
        for quantity in (0, -1, True, 1.5):
            with self.subTest(quantity=quantity), self.assertRaisesRegex(ValueError, "quantity"):
                summarize_sales([{
                    "order_id": "DEMO-BAD", "region": "North",
                    "quantity": quantity, "unit_price": "10.00",
                }], strict=True)

    def test_invalid_price_is_rejected(self):
        for price in ("-1.00", "NaN", "Infinity"):
            with self.subTest(price=price), self.assertRaisesRegex(ValueError, "unit price"):
                summarize_sales([{
                    "order_id": "DEMO-BAD", "region": "North",
                    "quantity": 1, "unit_price": price,
                }], strict=True)

    def test_money_uses_decimal_arithmetic(self):
        self.assertEqual(summarize_sales([{
            "order_id": "DEMO-CENTS", "region": "North", "quantity": 3, "unit_price": "0.10",
        }], strict=True), {"North": "0.30"})

    def test_empty_input(self):
        self.assertEqual(summarize_sales([], strict=True), {})


if __name__ == "__main__":
    unittest.main()
