"""Builder pattern: step-by-step order creation and the order rules."""
import unittest
from datetime import timedelta

from freshmart.models.order import TIME_SLOTS
from freshmart.models.user import K2703191_Customer
from freshmart.patterns.builder import K2703191_OrderBuilder
from freshmart.patterns.strategy import K2703191_PricingRegistry
from tests.helpers import TODAY, TOMORROW, product
from freshmart.utils import K2703191_ValidationError

MORNING, AFTERNOON = TIME_SLOTS[0], TIME_SLOTS[1]


class K2703191_BuilderTests(unittest.TestCase):

    def setUp(self):
        self.customer = K2703191_Customer("C001", "199012345678", "Ajith Manoharan", "0771234567",
                                          "12 Galle Road", "ajith@example.com", "x$y")

    def builder(self):
        return K2703191_OrderBuilder(K2703191_PricingRegistry(), TODAY)

    def valid(self):
        return (self.builder().for_customer(self.customer).add_item(product(price=500), 5)
                .delivery_date(TOMORROW).time_slot(AFTERNOON))

    def test_BD01_valid_order_is_built(self):
        """BD01 Normal: a complete, valid order is created as Placed."""
        order = self.valid().build("O0001")
        self.assertEqual(order.order_id, "O0001")
        self.assertEqual(order.status(), "Placed")
        self.assertEqual(order.product_total(), 2500)

    def test_BD02_empty_order_rejected(self):
        """BD02 Invalid: an order with no products is refused."""
        b = self.builder().for_customer(self.customer).delivery_date(TOMORROW).time_slot(MORNING)
        with self.assertRaises(K2703191_ValidationError) as ctx:
            b.build("O0001")
        self.assertIn("at least one product", str(ctx.exception))

    def test_BD03_low_and_out_of_stock_rejected(self):
        """BD03 Invalid: Low Stock and Out of Stock products cannot be ordered."""
        for qty in (0, 10):
            b = self.valid().add_item(product("P901", qty=qty), 1)
            self.assertTrue(any("cannot be ordered" in e for e in b.validate()))

    def test_BD04_quantity_above_stock_rejected(self):
        """BD04 Boundary: ordering more units than are in stock is refused."""
        b = self.valid().add_item(product("P902", qty=11), 12)
        self.assertTrue(any("Only 11 units" in e for e in b.validate()))

    def test_BD05_same_day_rejected(self):
        """BD05 Invalid: same-day delivery is not allowed."""
        self.assertTrue(self.valid().delivery_date(TODAY).validate())

    def test_BD06_tomorrow_and_day_14_allowed(self):
        """BD06 Boundary: tomorrow and 14 days ahead are both accepted (A4)."""
        self.assertEqual(self.valid().delivery_date(TOMORROW).validate(), [])
        self.assertEqual(self.valid().delivery_date(TODAY + timedelta(days=14)).validate(), [])

    def test_BD07_day_15_rejected(self):
        """BD07 Boundary: 15 days ahead is refused (A4)."""
        self.assertTrue(self.valid().delivery_date(TODAY + timedelta(days=15)).validate())

    def test_BD08_slot_required(self):
        """BD08 Invalid: an order without a time slot is refused."""
        b = self.builder().for_customer(self.customer).add_item(product(), 5).delivery_date(TOMORROW)
        self.assertTrue(any("time slot" in e for e in b.validate()))

    def test_BD09_minimum_order_value(self):
        """BD09 Boundary: Vegetables need LKR 2,000; 1,999.99 fails, 2,000 passes."""
        low = self.valid().remove_item("P900").add_item(product(price="1999.99"), 1)
        self.assertTrue(any("minimum order" in e for e in low.validate()))
        ok = self.valid().remove_item("P900").add_item(product(price="2000"), 1)
        self.assertEqual(ok.validate(), [])

    def test_BD10_mixed_order_uses_highest_minimum(self):
        """BD10 Normal: vegetables + household must reach LKR 4,000 (A12)."""
        b = self.valid().remove_item("P900").add_item(product(price=2500), 1)
        b.add_item(product("P903", "Household Essentials", price=1000), 1)
        self.assertTrue(any("Household Essentials" in e for e in b.validate()))

    def test_BD11_all_errors_reported_together(self):
        """BD11 Invalid: every broken rule is listed, not just the first."""
        self.assertGreaterEqual(len(self.builder().validate()), 4)

    def test_BD12_adding_same_product_merges_quantity(self):
        """BD12 Normal: adding a product twice increases its quantity."""
        b = self.valid().add_item(product(price=500), 3)
        self.assertEqual(b.items["P900"][1], 8)

    def test_BD13_prices_are_frozen(self):
        """BD13 Normal: later price changes do not alter a built order (A17)."""
        p = product(price=500)
        order = self.valid().remove_item("P900").add_item(p, 5).build("O0001")
        p.unit_price = 900
        self.assertEqual(order.lines[0].unit_price, 500)


if __name__ == "__main__":
    unittest.main()
