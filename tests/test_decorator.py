"""Decorator pattern: the layered bill and its business rules."""
import unittest
from decimal import Decimal

from freshmart.patterns.decorator import K2703191_BasicBill, K2703191_DiscountDecorator, create_bill
from freshmart.patterns.strategy import K2703191_PricingRegistry
from tests.helpers import line


class K2703191_DecoratorTests(unittest.TestCase):

    def setUp(self):
        self.pricing = K2703191_PricingRegistry()

    def parts(self, lines):
        bill = create_bill(lines, self.pricing)
        return dict(bill.get_breakdown()), bill.get_total()

    def test_DC01_no_discount_below_threshold(self):
        """DC01 Normal: LKR 5,000 of vegetables, no discount, fee 300, tax 5%."""
        parts, total = self.parts([line("Vegetables", 500, 10)])
        self.assertEqual(parts["Product total"], Decimal("5000.00"))
        self.assertEqual(parts["Discount"], Decimal("0.00"))
        self.assertEqual(parts["Delivery fee"], Decimal("300.00"))
        self.assertEqual(parts["Tax"], Decimal("250.00"))
        self.assertEqual(total, Decimal("5550.00"))

    def test_DC02_exactly_10000_gets_no_discount(self):
        """DC02 Boundary: a total of exactly LKR 10,000 does not exceed the limit (A8)."""
        parts, _ = self.parts([line("Dairy", 1000, 10)])
        self.assertEqual(parts["Discount"], Decimal("0.00"))

    def test_DC03_just_above_10000_gets_discount(self):
        """DC03 Boundary: LKR 10,000.01 qualifies for the discount (A8)."""
        parts, _ = self.parts([line("Dairy", "10000.01", 1)])
        self.assertEqual(parts["Discount"], Decimal("800.00"))

    def test_DC04_mixed_order_uses_each_category_rate(self):
        """DC04 Normal: mixed order applies each category's own rates (A9-A11)."""
        parts, total = self.parts([line("Vegetables", 480, 10), line("Dairy", 1450, 5)])
        self.assertEqual(parts["Product total"], Decimal("12050.00"))
        self.assertEqual(parts["Discount"], Decimal("820.00"))      # 240 + 580
        self.assertEqual(parts["Delivery fee"], Decimal("400.00"))  # highest fee (A10)
        self.assertEqual(parts["Tax"], Decimal("761.60"))           # 228 + 533.60 on discounted values
        self.assertEqual(total, Decimal("12391.60"))

    def test_DC05_layers_follow_brief_order(self):
        """DC05 Normal: breakdown order is total, discount, fee, tax."""
        bill = create_bill([line("Fruits", 3000, 1)], self.pricing)
        self.assertEqual([name for name, _ in bill.get_breakdown()],
                         ["Product total", "Discount", "Delivery fee", "Tax"])

    def test_DC06_each_layer_changes_running_total(self):
        """DC06 Normal: a single decorator only adds its own step."""
        basic = K2703191_BasicBill([line("Household Essentials", 6000, 2)])
        discounted = K2703191_DiscountDecorator(basic, self.pricing)
        self.assertEqual(discounted.get_total(), Decimal("10800.00"))


if __name__ == "__main__":
    unittest.main()
