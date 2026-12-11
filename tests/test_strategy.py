"""Strategy pattern: category rates from Table 1."""
import unittest
from decimal import Decimal

from freshmart.patterns.strategy import K2703191_PricingRegistry, K2703191_PricingStrategy

TABLE_1 = {  # category: (fee, minimum order, discount rate, tax rate)
    "Vegetables": ("300", "2000", "0.05", "0.05"),
    "Fruits": ("350", "2500", "0.05", "0.05"),
    "Dairy": ("400", "3000", "0.08", "0.08"),
    "Household Essentials": ("500", "4000", "0.10", "0.10"),
}


class K2703191_StrategyTests(unittest.TestCase):

    def setUp(self):
        self.registry = K2703191_PricingRegistry()

    def test_ST01_rates_match_table_1(self):
        """ST01 Normal: every category returns the fee, minimum and rates in Table 1."""
        for cat, (fee, minimum, disc, tax) in TABLE_1.items():
            s = self.registry.get(cat)
            self.assertEqual(s.delivery_fee(), Decimal(fee))
            self.assertEqual(s.minimum_order(), Decimal(minimum))
            self.assertEqual(s.discount(Decimal("1000")), Decimal("1000") * Decimal(disc))
            self.assertEqual(s.tax(Decimal("1000")), Decimal("1000") * Decimal(tax))

    def test_ST02_unknown_category_rejected(self):
        """ST02 Invalid: an unknown category raises an error."""
        with self.assertRaises(ValueError):
            self.registry.get("Bakery")

    def test_ST03_new_category_needs_no_billing_change(self):
        """ST03 Normal: a new strategy can be registered without changing other code."""
        class Bakery(K2703191_PricingStrategy):
            category = "Bakery"

            def delivery_fee(self):
                return Decimal("250")

            def minimum_order(self):
                return Decimal("1500")

            def discount_rate(self):
                return Decimal("0.03")

            def tax_rate(self):
                return Decimal("0.02")

        self.registry.register(Bakery())
        self.assertIn("Bakery", self.registry.categories())
        self.assertEqual(self.registry.get("Bakery").tax(Decimal("1000")), Decimal("20.00"))

    def test_ST04_rounding_to_two_decimals(self):
        """ST04 Boundary: results are rounded half-up to 2 decimals."""
        self.assertEqual(self.registry.get("Dairy").tax(Decimal("0.0625")), Decimal("0.01"))


if __name__ == "__main__":
    unittest.main()
