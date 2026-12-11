"""System tests: administrator, customer account, browsing, orders and invoices."""
import os
import unittest
from decimal import Decimal

from freshmart.models.order import TIME_SLOTS
from freshmart.system.freshmart_system import K2703191_FreshMartSystem
from tests.helpers import K2703191_SystemTestCase, TODAY, TOMORROW
from freshmart.utils import K2703191_FreshMartError, K2703191_ValidationError

NEW_CUSTOMER = {"nic": "200145678912", "full_name": "Kavindi Silva", "contact_number": "0712345678",
                "delivery_address": "45 Kandy Road, Kadawatha", "email": "kavindi@example.com"}


class K2703191_AdminTests(K2703191_SystemTestCase):

    def test_AD01_add_product(self):
        """AD01 Normal: the admin adds a product, which gets the next ID."""
        p = self.system.add_product({"name": "Spinach 250g", "category": "Vegetables",
                                     "unit_price": "220", "stock_qty": "30"})
        self.assertEqual(p.product_id, "P025")
        self.assertEqual(self.system.find_product("P025").name, "Spinach 250g")

    def test_AD02_invalid_product_rejected(self):
        """AD02 Invalid: blank name, unknown category, negative price and text stock are refused."""
        with self.assertRaises(K2703191_ValidationError) as ctx:
            self.system.add_product({"name": "", "category": "Bakery", "unit_price": "-5", "stock_qty": "ten"})
        self.assertEqual(len(ctx.exception.errors), 4)

    def test_AD03_update_product(self):
        """AD03 Normal: the admin changes a product's price."""
        self.system.update_product("P001", {"name": "Carrots 1kg", "category": "Vegetables",
                                            "unit_price": "500", "stock_qty": "60"})
        self.assertEqual(self.system.find_product("P001").unit_price, Decimal("500.00"))

    def test_AD04_stock_update_changes_status(self):
        """AD04 Boundary: 11 is In Stock, 10 is Low Stock and 0 is Out of Stock (A5)."""
        for qty, status in ((11, "In Stock"), (10, "Low Stock"), (1, "Low Stock"), (0, "Out of Stock")):
            self.assertEqual(self.system.update_stock("P001", qty).stock_status(), status)

    def test_AD05_negative_stock_rejected(self):
        """AD05 Invalid: a negative stock quantity is refused."""
        with self.assertRaises(K2703191_ValidationError):
            self.system.update_stock("P001", -1)

    def test_AD06_remove_product(self):
        """AD06 Normal: a removed product can no longer be found."""
        self.system.remove_product("P002")
        with self.assertRaises(K2703191_FreshMartError):
            self.system.find_product("P002")

    def test_AD07_inventory_by_category(self):
        """AD07 Normal: viewing by category returns only that category."""
        dairy = self.system.search_products("", "Dairy")
        self.assertEqual(len(dairy), 6)
        self.assertTrue(all(p.category == "Dairy" for p in dairy))

    def test_AD08_admin_login(self):
        """AD08 Normal: the admin logs in and gets the admin role."""
        self.assertEqual(self.system.login("admin@freshmart.lk", "Admin@123").role(), "admin")


class K2703191_CustomerAccountTests(K2703191_SystemTestCase):

    def test_CU01_register_and_login(self):
        """CU01 Normal: a new customer registers and can log in."""
        self.system.register_customer(NEW_CUSTOMER, "secret1")
        self.assertEqual(self.system.login("kavindi@example.com", "secret1").full_name, "Kavindi Silva")

    def test_CU02_old_nic_format_accepted(self):
        """CU02 Normal: the old 9 digits + V format is accepted."""
        self.system.register_customer(dict(NEW_CUSTOMER, nic="912345678V"), "secret1")

    def test_CU03_invalid_details_rejected(self):
        """CU03 Invalid: bad NIC, 9-digit phone and bad email are all reported."""
        bad = dict(NEW_CUSTOMER, nic="12345", contact_number="071234567", email="kavindi@")
        with self.assertRaises(K2703191_ValidationError) as ctx:
            self.system.register_customer(bad, "secret1")
        self.assertEqual(len(ctx.exception.errors), 3)

    def test_CU04_duplicate_nic_and_email_rejected(self):
        """CU04 Invalid: an NIC or email that is already registered is refused (A14)."""
        dup = dict(NEW_CUSTOMER, nic="199012345678", email="ajith@example.com")
        with self.assertRaises(K2703191_ValidationError) as ctx:
            self.system.register_customer(dup, "secret1")
        self.assertEqual(len(ctx.exception.errors), 2)

    def test_CU05_wrong_password(self):
        """CU05 Invalid: a wrong password is refused."""
        with self.assertRaises(K2703191_FreshMartError):
            self.system.login("ajith@example.com", "wrong")

    def test_CU06_update_profile(self):
        """CU06 Normal: a customer updates their address and password."""
        self.system.update_profile(self.customer, {"delivery_address": "7 Lake Drive, Kandy"}, "newpass1")
        again = K2703191_FreshMartSystem(self.data_dir, TODAY).login("ajith@example.com", "newpass1")
        self.assertEqual(again.delivery_address, "7 Lake Drive, Kandy")

    def test_CU07_password_is_not_stored_in_plain_text(self):
        """CU07 Normal: the saved password is a salted hash."""
        with open(os.path.join(self.data_dir, "customers.json"), encoding="utf-8") as file:
            self.assertNotIn("Demo@123", file.read())


class K2703191_BrowseTests(K2703191_SystemTestCase):

    def test_BR01_search_by_name(self):
        """BR01 Normal: searching 'milk' finds both milk products, ignoring case."""
        names = {p.name for p in self.system.search_products("MILK")}
        self.assertEqual(names, {"Fresh Milk 1L", "Milk Powder 400g"})

    def test_BR02_search_by_id(self):
        """BR02 Normal: searching an exact product ID returns that product."""
        self.assertEqual([p.product_id for p in self.system.search_products("p013")], ["P013"])

    def test_BR03_search_no_match(self):
        """BR03 Invalid: a search with no match returns an empty list."""
        self.assertEqual(self.system.search_products("chocolate"), [])

    def test_BR04_browse_by_category(self):
        """BR04 Normal: browsing Fruits lists only fruit products."""
        fruits = self.system.search_products("", "Fruits")
        self.assertTrue(fruits and all(p.category == "Fruits" for p in fruits))


class K2703191_OrderTests(K2703191_SystemTestCase):

    def place(self, items=(("P001", 10), ("P015", 5))):
        b = self.system.new_order(self.customer)
        for pid, qty in items:
            b.add_item(self.system.find_product(pid), qty)
        b.delivery_date(TOMORROW).time_slot(TIME_SLOTS[0])
        return self.system.place_order(b)

    def test_OR01_place_order_reduces_stock(self):
        """OR01 Normal: placing an order saves it and reduces stock (A6)."""
        order = self.place()
        reloaded = K2703191_FreshMartSystem(self.data_dir, TODAY)
        self.assertEqual(reloaded.find_order(order.order_id).status(), "Placed")
        self.assertEqual(reloaded.find_product("P001").stock_qty, 50)

    def test_OR02_history_newest_first(self):
        """OR02 Normal: order history lists the customer's orders, newest first."""
        first, second = self.place(), self.place()
        ids = [o.order_id for o in self.system.orders_for("C001")]
        self.assertEqual(ids, [second.order_id, first.order_id])

    def test_OR03_cannot_cancel_after_dispatch(self):
        """OR03 Invalid: the customer cannot cancel once the admin has dispatched."""
        order = self.place()
        self.system.advance_order(order.order_id)
        with self.assertRaises(K2703191_FreshMartError):
            self.system.cancel_order(order.order_id, self.customer)

    def test_OR04_cannot_cancel_someone_elses_order(self):
        """OR04 Invalid: a customer cannot cancel another customer's order."""
        order = self.place()
        other = self.system.register_customer(NEW_CUSTOMER, "secret1")
        with self.assertRaises(K2703191_FreshMartError):
            self.system.cancel_order(order.order_id, other)

    def test_OR05_out_of_stock_order_refused(self):
        """OR05 Invalid: an order containing an Out of Stock product is refused."""
        with self.assertRaises(K2703191_ValidationError):
            self.place(items=(("P001", 10), ("P006", 1)))

    def test_OR06_invoice_contents(self):
        """OR06 Normal: the invoice shows customer, products and every bill figure."""
        order = self.place()
        invoice = self.system.create_invoice(order)
        self.assertEqual(invoice.final_amount, Decimal("12391.60"))
        text = invoice.to_text()
        for expected in ("Ajith Manoharan", "199012345678", "P001", "Cheddar Cheese 200g", "Dairy",
                         "LKR 12,050.00", "LKR 820.00", "LKR 400.00", "LKR 761.60", "LKR 12,391.60"):
            self.assertIn(expected, text)


if __name__ == "__main__":
    unittest.main()
