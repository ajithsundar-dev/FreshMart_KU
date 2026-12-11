"""OBSERVER PATTERN - tell interested objects when an order's status changes.

The order (subject) keeps a list of observers and calls update() on each one.
The order does not know what the observers do, so a new reaction (for
example an SMS sender) can be added without changing the Order class.
"""
from abc import ABC, abstractmethod


class K2703191_OrderObserver(ABC):
    """Interface for anything that wants to hear about status changes."""

    @abstractmethod
    def update(self, order, old_status, new_status):
        pass


class K2703191_OrderSubject:
    """Gives an order a list of observers and the methods to manage them."""

    def __init__(self):
        self.observers = []

    def attach(self, observer):
        if observer not in self.observers:
            self.observers.append(observer)

    def detach(self, observer):
        if observer in self.observers:
            self.observers.remove(observer)

    def notify_observers(self, old_status, new_status):
        for observer in self.observers:
            observer.update(self, old_status, new_status)


class K2703191_CustomerNotifier(K2703191_OrderObserver):
    """Concrete observer: writes a message into the customer's inbox (A15)."""

    MESSAGES = {
        "Placed": "Your order {id} has been placed for delivery on {date}, {slot}.",
        "Out for Delivery": "Good news! Your order {id} is out for delivery.",
        "Delivered": "Your order {id} has been delivered. Thank you for shopping with FreshMart.",
        "Cancelled": "Your order {id} has been cancelled.",
    }

    def __init__(self, system):
        self.system = system  # the K2703191_FreshMartSystem that stores the notifications

    def update(self, order, old_status, new_status):
        message = self.MESSAGES[new_status].format(id=order.order_id, date=order.delivery_date.isoformat(),
                                                   slot=order.time_slot)
        self.system.add_notification(order.customer_id, order.order_id, message)


class K2703191_StockRestorer(K2703191_OrderObserver):
    """Concrete observer: puts the stock back when an order is cancelled (A6)."""

    def __init__(self, system):
        self.system = system

    def update(self, order, old_status, new_status):
        if new_status != "Cancelled":
            return
        for line in order.lines:
            product = self.system.find_product_or_none(line.product_id)
            if product is not None:  # the product may have been removed since
                product.stock_qty += line.quantity
