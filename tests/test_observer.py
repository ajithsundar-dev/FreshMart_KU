"""Observer pattern: notifications on every status change."""
import unittest
from datetime import date

from freshmart.models.order import TIME_SLOTS, K2703191_Order
from freshmart.patterns.observer import K2703191_OrderObserver
from tests.helpers import K2703191_SystemTestCase, TOMORROW, line


class Recorder(K2703191_OrderObserver):
    """A test observer that simply remembers every change it hears about."""

    def __init__(self):
        self.events = []

    def update(self, order, old_status, new_status):
        self.events.append((old_status, new_status))


class K2703191_ObserverUnitTests(unittest.TestCase):

    def setUp(self):
        self.order = K2703191_Order("O0001", "C001", [line("Fruits", 3000)], date(2026, 12, 6), TIME_SLOTS[2])
        self.recorder = Recorder()
        self.order.attach(self.recorder)

    def test_OB01_every_change_is_reported(self):
        """OB01 Normal: observers hear about each status change in order."""
        self.order.dispatch()
        self.order.deliver()
        self.assertEqual(self.recorder.events,
                         [("Placed", "Out for Delivery"), ("Out for Delivery", "Delivered")])

    def test_OB02_detached_observer_hears_nothing(self):
        """OB02 Normal: a detached observer is no longer notified."""
        self.order.detach(self.recorder)
        self.order.cancel()
        self.assertEqual(self.recorder.events, [])

    def test_OB03_refused_change_sends_nothing(self):
        """OB03 Invalid: a refused transition does not notify anyone."""
        try:
            self.order.deliver()
        except Exception:
            pass
        self.assertEqual(self.recorder.events, [])

    def test_OB04_same_observer_attached_once(self):
        """OB04 Boundary: attaching the same observer twice notifies it once."""
        self.order.attach(self.recorder)
        self.order.cancel()
        self.assertEqual(len(self.recorder.events), 1)


class K2703191_ObserverSystemTests(K2703191_SystemTestCase):

    def place(self, qty=10):
        builder = self.system.new_order(self.customer)
        builder.add_item(self.system.find_product("P001"), qty).delivery_date(TOMORROW).time_slot(TIME_SLOTS[0])
        return self.system.place_order(builder)

    def test_OB05_customer_inbox_gets_each_status(self):
        """OB05 Normal: placed, out for delivery and delivered all reach the inbox."""
        order = self.place()
        self.system.advance_order(order.order_id)
        self.system.advance_order(order.order_id)
        messages = [n.message for n in self.system.inbox("C001")]
        self.assertEqual(len(messages), 3)
        self.assertIn("delivered", messages[0])
        self.assertIn("placed", messages[2])

    def test_OB06_cancel_restores_stock(self):
        """OB06 Normal: cancelling returns the stock through StockRestorer (A6)."""
        before = self.system.find_product("P001").stock_qty
        order = self.place(qty=10)
        self.assertEqual(self.system.find_product("P001").stock_qty, before - 10)
        self.system.cancel_order(order.order_id, self.customer)
        self.assertEqual(self.system.find_product("P001").stock_qty, before)


if __name__ == "__main__":
    unittest.main()
