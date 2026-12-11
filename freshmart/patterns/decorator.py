"""DECORATOR PATTERN - build the final bill in layers.

The brief gives a fixed order for the bill:
    1. product total  2. discount  3. delivery fee  4. tax  5. final amount
Each step is one decorator that wraps the step before it:
    Tax( DeliveryFee( Discount( BasicBill ) ) )
Calling get_total() on the outer layer runs every step in turn (step 5).

Rules (see the assumptions table):
    A8  discount only if the product total is more than LKR 10,000
    A9  each category uses its own discount and tax rate
    A10 one delivery fee per order: the highest fee among its categories
    A11 tax is charged on the discounted product value, not on the fee
"""
from abc import ABC, abstractmethod
from decimal import Decimal

from freshmart.utils import money

DISCOUNT_THRESHOLD = Decimal("10000")


def category_totals(lines):
    """Product value of each category in the order, e.g. {'Dairy': 7250.00}."""
    totals = {}
    for line in lines:
        totals[line.category] = totals.get(line.category, Decimal("0")) + line.line_total()
    return totals


class K2703191_Bill(ABC):
    """Component interface shared by the basic bill and every decorator."""

    @abstractmethod
    def get_total(self):
        """Running total after this layer."""

    @abstractmethod
    def get_breakdown(self):
        """List of (step name, amount) for every layer so far."""

    @abstractmethod
    def get_lines(self):
        """The order lines the bill is for."""


class K2703191_BasicBill(K2703191_Bill):
    """Concrete component - step 1: the sum of unit price x quantity."""

    def __init__(self, lines):
        self.lines = lines

    def get_total(self):
        return money(sum((line.line_total() for line in self.lines), Decimal("0")))

    def get_breakdown(self):
        return [("Product total", self.get_total())]

    def get_lines(self):
        return self.lines


class K2703191_BillDecorator(K2703191_Bill):
    """Base decorator. It wraps another bill and passes calls through to it."""

    def __init__(self, bill, pricing):
        self.bill = bill          # the layer being wrapped
        self.pricing = pricing    # K2703191_PricingRegistry (Strategy pattern)

    def get_total(self):
        return self.bill.get_total()

    def get_breakdown(self):
        return self.bill.get_breakdown()

    def get_lines(self):
        return self.bill.get_lines()

    def category_discount(self, category, subtotal):
        """Discount for one category, or zero when the order is not over LKR 10,000 (A8)."""
        product_total = sum(category_totals(self.get_lines()).values(), Decimal("0"))
        if product_total > DISCOUNT_THRESHOLD:
            return self.pricing.get(category).discount(subtotal)
        return Decimal("0.00")


class K2703191_DiscountDecorator(K2703191_BillDecorator):
    """Step 2: subtract each category's discount."""

    def discount(self):
        totals = category_totals(self.get_lines())
        return money(sum((self.category_discount(cat, sub) for cat, sub in totals.items()), Decimal("0")))

    def get_total(self):
        return money(self.bill.get_total() - self.discount())

    def get_breakdown(self):
        return self.bill.get_breakdown() + [("Discount", self.discount())]


class K2703191_DeliveryFeeDecorator(K2703191_BillDecorator):
    """Step 3: add one delivery fee, the highest among the order's categories (A10)."""

    def fee(self):
        fees = [self.pricing.get(cat).delivery_fee() for cat in category_totals(self.get_lines())]
        return max(fees, default=Decimal("0.00"))

    def get_total(self):
        return money(self.bill.get_total() + self.fee())

    def get_breakdown(self):
        return self.bill.get_breakdown() + [("Delivery fee", self.fee())]


class K2703191_TaxDecorator(K2703191_BillDecorator):
    """Step 4: add each category's tax on its discounted product value (A11)."""

    def tax(self):
        total = Decimal("0")
        for cat, sub in category_totals(self.get_lines()).items():
            taxable = sub - self.category_discount(cat, sub)
            total += self.pricing.get(cat).tax(taxable)
        return money(total)

    def get_total(self):
        return money(self.bill.get_total() + self.tax())

    def get_breakdown(self):
        return self.bill.get_breakdown() + [("Tax", self.tax())]


def create_bill(lines, pricing):
    """Wrap the layers in the order the brief gives and return the outer layer."""
    bill = K2703191_BasicBill(lines)
    bill = K2703191_DiscountDecorator(bill, pricing)
    bill = K2703191_DeliveryFeeDecorator(bill, pricing)
    bill = K2703191_TaxDecorator(bill, pricing)
    return bill
