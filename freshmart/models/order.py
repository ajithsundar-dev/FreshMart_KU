"""Order and OrderLine classes.

The order is the *context* of the State pattern (it passes status changes to
its current state object) and the *subject* of the Observer pattern (it tells
its observers whenever its status changes).
"""
from datetime import date, datetime
from decimal import Decimal

from freshmart.patterns.observer import K2703191_OrderSubject
from freshmart.patterns.state import K2703191_PlacedState, state_from_name
from freshmart.utils import money

# The three fixed delivery time slots (A3)
TIME_SLOTS = ["Morning (08:00 - 12:00)", "Afternoon (12:00 - 16:00)", "Evening (16:00 - 20:00)"]


class K2703191_OrderLine:
    """One product in an order.

    The name, category and price are copied from the product when the order
    is placed, so a later price change does not alter old invoices (A17).
    """

    def __init__(self, product_id, product_name, category, unit_price, quantity):
        self.product_id = product_id
        self.product_name = product_name
        self.category = category
        self.unit_price = money(unit_price)
        self.quantity = int(quantity)

    def line_total(self):
        return money(self.unit_price * self.quantity)

    def to_dict(self):
        return {"product_id": self.product_id, "product_name": self.product_name, "category": self.category,
                "unit_price": str(self.unit_price), "quantity": self.quantity}

    @staticmethod
    def from_dict(data):
        return K2703191_OrderLine(data["product_id"], data["product_name"], data["category"],
                                  data["unit_price"], data["quantity"])


class K2703191_Order(K2703191_OrderSubject):
    """A delivery order. New orders are created by K2703191_OrderBuilder."""

    def __init__(self, order_id, customer_id, lines, delivery_date, time_slot, placed_at=None, state=None):
        super().__init__()  # sets up the observer list
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines = lines
        self.delivery_date = delivery_date
        self.time_slot = time_slot
        self.placed_at = placed_at or datetime.now()
        self.state = state or K2703191_PlacedState()

    # State pattern: the order simply asks its current state to do the work
    def dispatch(self):
        self.state.dispatch(self)

    def deliver(self):
        self.state.deliver(self)

    def cancel(self):
        self.state.cancel(self)

    def can_cancel(self):
        return self.state.can_cancel()

    def status(self):
        return self.state.name()

    def change_state(self, new_state):
        """Called by the state objects. Switches state, then tells the observers."""
        old_status = self.status()
        self.state = new_state
        self.notify_observers(old_status, new_state.name())

    def product_total(self):
        return money(sum((line.line_total() for line in self.lines), Decimal("0")))

    def item_count(self):
        return sum(line.quantity for line in self.lines)

    def to_dict(self):
        return {"order_id": self.order_id, "customer_id": self.customer_id,
                "lines": [line.to_dict() for line in self.lines],
                "delivery_date": self.delivery_date.isoformat(), "time_slot": self.time_slot,
                "placed_at": self.placed_at.isoformat(timespec="seconds"), "status": self.status()}

    @staticmethod
    def from_dict(data):
        lines = [K2703191_OrderLine.from_dict(row) for row in data["lines"]]
        return K2703191_Order(data["order_id"], data["customer_id"], lines,
                              date.fromisoformat(data["delivery_date"]), data["time_slot"],
                              datetime.fromisoformat(data["placed_at"]), state_from_name(data["status"]))
