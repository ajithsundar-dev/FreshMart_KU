"""STRATEGY PATTERN - category pricing rules (Table 1 of the brief).

Each product category is its own strategy class with its own delivery fee,
minimum order value, discount rate and tax rate. The billing code only calls
the methods of K2703191_PricingStrategy, so it never needs an
"if category == ..." chain. A new category is one new class plus one
register() call.
"""
from abc import ABC, abstractmethod
from decimal import Decimal

from freshmart.utils import money


class K2703191_PricingStrategy(ABC):
    """The strategy interface. Every category must give these four values."""

    category = ""

    @abstractmethod
    def delivery_fee(self):
        pass

    @abstractmethod
    def minimum_order(self):
        pass

    @abstractmethod
    def discount_rate(self):
        pass

    @abstractmethod
    def tax_rate(self):
        pass

    # The two calculations are the same for every category, so they live here.
    def discount(self, amount):
        return money(amount * self.discount_rate())

    def tax(self, amount):
        return money(amount * self.tax_rate())


class K2703191_VegetablePricing(K2703191_PricingStrategy):
    category = "Vegetables"

    def delivery_fee(self):
        return Decimal("300.00")

    def minimum_order(self):
        return Decimal("2000.00")

    def discount_rate(self):
        return Decimal("0.05")

    def tax_rate(self):
        return Decimal("0.05")


class K2703191_FruitPricing(K2703191_PricingStrategy):
    category = "Fruits"

    def delivery_fee(self):
        return Decimal("350.00")

    def minimum_order(self):
        return Decimal("2500.00")

    def discount_rate(self):
        return Decimal("0.05")

    def tax_rate(self):
        return Decimal("0.05")


class K2703191_DairyPricing(K2703191_PricingStrategy):
    category = "Dairy"

    def delivery_fee(self):
        return Decimal("400.00")

    def minimum_order(self):
        return Decimal("3000.00")

    def discount_rate(self):
        return Decimal("0.08")

    def tax_rate(self):
        return Decimal("0.08")


class K2703191_HouseholdPricing(K2703191_PricingStrategy):
    category = "Household Essentials"

    def delivery_fee(self):
        return Decimal("500.00")

    def minimum_order(self):
        return Decimal("4000.00")

    def discount_rate(self):
        return Decimal("0.10")

    def tax_rate(self):
        return Decimal("0.10")


class K2703191_PricingRegistry:
    """Finds the right strategy for a category name."""

    def __init__(self):
        self.strategies = {}
        for strategy in (K2703191_VegetablePricing(), K2703191_FruitPricing(),
                         K2703191_DairyPricing(), K2703191_HouseholdPricing()):
            self.register(strategy)

    def register(self, strategy):
        self.strategies[strategy.category] = strategy

    def get(self, category):
        if category not in self.strategies:
            raise ValueError(f"Unknown category '{category}'")
        return self.strategies[category]

    def categories(self):
        return list(self.strategies.keys())
