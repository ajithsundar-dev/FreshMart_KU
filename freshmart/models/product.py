"""Product class. The stock status is worked out from the quantity (assumption A5)."""
from freshmart.utils import money

IN_STOCK = "In Stock"
LOW_STOCK = "Low Stock"
OUT_OF_STOCK = "Out of Stock"
LOW_STOCK_LIMIT = 10  # 1 to 10 units counts as Low Stock


class K2703191_Product:

    def __init__(self, product_id, name, category, unit_price, stock_qty):
        self.product_id = product_id
        self.name = name.strip()
        self.category = category
        self.unit_price = money(unit_price)
        self.stock_qty = int(stock_qty)

    def stock_status(self):
        """Calculated every time, so the status and quantity can never disagree."""
        if self.stock_qty <= 0:
            return OUT_OF_STOCK
        if self.stock_qty <= LOW_STOCK_LIMIT:
            return LOW_STOCK
        return IN_STOCK

    def is_orderable(self):
        """Only In Stock products can be ordered (A6)."""
        return self.stock_status() == IN_STOCK

    def to_dict(self):
        return {"product_id": self.product_id, "name": self.name, "category": self.category,
                "unit_price": str(self.unit_price), "stock_qty": self.stock_qty}

    @staticmethod
    def from_dict(data):
        return K2703191_Product(data["product_id"], data["name"], data["category"],
                                data["unit_price"], data["stock_qty"])
