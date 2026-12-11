"""Shared test set-up: a fresh copy of the sample data for every test."""
import shutil
import tempfile
import unittest
from datetime import date, timedelta

from freshmart.models.order import K2703191_OrderLine
from freshmart.models.product import K2703191_Product
from freshmart.seed_data import seed
from freshmart.system.freshmart_system import K2703191_FreshMartSystem

TODAY = date(2026, 12, 5)  # a fixed "today", so the date tests never depend on the real clock
TOMORROW = TODAY + timedelta(days=1)


def line(category, price, qty=1, pid="P999"):
    return K2703191_OrderLine(pid, "Test " + category, category, price, qty)


def product(pid="P900", category="Vegetables", price=500, qty=50):
    return K2703191_Product(pid, "Test " + pid, category, price, qty)


class K2703191_SystemTestCase(unittest.TestCase):
    """Each test works on its own temporary data folder."""

    def setUp(self):
        self.data_dir = tempfile.mkdtemp()
        seed(self.data_dir)
        self.system = K2703191_FreshMartSystem(self.data_dir, today=TODAY)
        self.customer = self.system.login("ajith@example.com", "Demo@123")

    def tearDown(self):
        shutil.rmtree(self.data_dir, ignore_errors=True)
