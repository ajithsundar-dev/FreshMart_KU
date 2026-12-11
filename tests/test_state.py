"""State pattern: allowed and refused order transitions."""
import unittest
from datetime import date

from freshmart.models.order import TIME_SLOTS, K2703191_Order
from tests.helpers import line
from freshmart.utils import K2703191_InvalidTransitionError


def new_order():
    return K2703191_Order("O0001", "C001", [line("Fruits", 3000)], date(2026, 12, 6),
                          TIME_SLOTS[0])


class K2703191_StateTests(unittest.TestCase):

    def test_SA01_new_order_is_placed(self):
        """SA01 Normal: a new order starts as Placed and can be cancelled."""
        order = new_order()
        self.assertEqual(order.status(), "Placed")
        self.assertTrue(order.can_cancel())

    def test_SA02_full_lifecycle(self):
        """SA02 Normal: Placed -> Out for Delivery -> Delivered."""
        order = new_order()
        order.dispatch()
        self.assertEqual(order.status(), "Out for Delivery")
        order.deliver()
        self.assertEqual(order.status(), "Delivered")

    def test_SA03_cancel_while_placed(self):
        """SA03 Normal: a Placed order can be cancelled."""
        order = new_order()
        order.cancel()
        self.assertEqual(order.status(), "Cancelled")

    def test_SA04_cannot_cancel_out_for_delivery(self):
        """SA04 Invalid: cancelling an order that is Out for Delivery is refused."""
        order = new_order()
        order.dispatch()
        with self.assertRaises(K2703191_InvalidTransitionError):
            order.cancel()
        self.assertEqual(order.status(), "Out for Delivery")

    def test_SA05_cannot_skip_a_step(self):
        """SA05 Invalid: a Placed order cannot jump straight to Delivered."""
        with self.assertRaises(K2703191_InvalidTransitionError):
            new_order().deliver()

    def test_SA06_final_states_refuse_everything(self):
        """SA06 Invalid: Delivered and Cancelled orders cannot change again."""
        delivered = new_order()
        delivered.dispatch()
        delivered.deliver()
        cancelled = new_order()
        cancelled.cancel()
        for order in (delivered, cancelled):
            for action in (order.dispatch, order.deliver, order.cancel):
                with self.assertRaises(K2703191_InvalidTransitionError):
                    action()

    def test_SA07_state_survives_save_and_load(self):
        """SA07 Normal: the status is rebuilt correctly from saved data."""
        order = new_order()
        order.dispatch()
        again = K2703191_Order.from_dict(order.to_dict())
        self.assertEqual(again.status(), "Out for Delivery")
        self.assertFalse(again.can_cancel())


if __name__ == "__main__":
    unittest.main()
