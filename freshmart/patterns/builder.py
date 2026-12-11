"""BUILDER PATTERN - build a delivery order step by step.

The customer screen adds the parts of an order one at a time (customer,
products, delivery date, time slot). Nothing is created until build() is
called, and build() first checks every order rule, so an invalid order can
never exist.
"""
from datetime import timedelta
from decimal import Decimal

from freshmart.models.order import TIME_SLOTS, K2703191_Order, K2703191_OrderLine
from freshmart.utils import K2703191_ValidationError, fmt, money

MAX_DAYS_AHEAD = 14  # A4: delivery can be booked up to 14 days ahead


class K2703191_OrderBuilder:

    def __init__(self, pricing, today):
        self.pricing = pricing      # K2703191_PricingRegistry (Strategy pattern)
        self.today = today
        self.customer = None
        self.items = {}             # product_id -> [product, quantity]
        self.date = None
        self.slot = None

    # ---- building steps. Each one returns self so calls can be chained. ----
    def for_customer(self, customer):
        self.customer = customer
        return self

    def add_item(self, product, quantity):
        """Add a product. Adding the same product again increases its quantity."""
        if product.product_id in self.items:
            self.items[product.product_id][1] += int(quantity)
        else:
            self.items[product.product_id] = [product, int(quantity)]
        return self

    def remove_item(self, product_id):
        self.items.pop(product_id, None)
        return self

    def delivery_date(self, day):
        self.date = day
        return self

    def time_slot(self, slot):
        self.slot = slot
        return self

    # ---- helpers used by the basket in the GUI ----
    def get_lines(self):
        """Order lines using the current product prices (copied, see A17)."""
        return [K2703191_OrderLine(p.product_id, p.name, p.category, p.unit_price, qty)
                for p, qty in self.items.values()]

    def product_total(self):
        return money(sum((line.line_total() for line in self.get_lines()), Decimal("0")))

    # ---- checking the rules and building the final product ----
    def validate(self):
        """Return a list of every broken rule. An empty list means the order is valid."""
        errors = []
        if self.customer is None:
            errors.append("A customer must be selected.")
        if not self.items:
            errors.append("The order must contain at least one product.")
        for product, qty in self.items.values():
            if qty <= 0:
                errors.append(f"Quantity for {product.name} must be at least 1.")
            elif not product.is_orderable():
                errors.append(f"{product.name} is {product.stock_status()} and cannot be ordered.")
            elif qty > product.stock_qty:
                errors.append(f"Only {product.stock_qty} units of {product.name} are available.")

        if self.date is None:
            errors.append("A delivery date must be selected.")
        elif self.date <= self.today:
            errors.append("Same-day or past delivery is not allowed. Choose tomorrow or later.")
        elif self.date > self.today + timedelta(days=MAX_DAYS_AHEAD):
            errors.append(f"Delivery can be booked at most {MAX_DAYS_AHEAD} days ahead.")

        if self.slot not in TIME_SLOTS:
            errors.append("A delivery time slot must be selected.")

        # A12: a mixed order must reach the highest minimum among its categories
        if self.items:
            categories = {p.category for p, qty in self.items.values()}
            strictest = max(categories, key=lambda c: self.pricing.get(c).minimum_order())
            minimum = self.pricing.get(strictest).minimum_order()
            if self.product_total() < minimum:
                errors.append(f"The minimum order value for {strictest} is {fmt(minimum)}. "
                              f"Your product total is {fmt(self.product_total())}.")
        return errors

    def build(self, order_id):
        """Return the finished order, or raise an error listing every problem."""
        errors = self.validate()
        if errors:
            raise K2703191_ValidationError(errors)
        return K2703191_Order(order_id, self.customer.user_id, self.get_lines(), self.date, self.slot)
