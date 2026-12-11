"""Invoice for one order. The amounts come from the layered bill (Decorator pattern)."""
from freshmart.utils import fmt


class K2703191_Invoice:

    def __init__(self, customer, order, bill):
        self.invoice_no = "INV-" + order.order_id
        self.customer = customer
        self.order = order
        # read each step of the bill: product total, discount, delivery fee, tax
        parts = dict(bill.get_breakdown())
        self.product_total = parts["Product total"]
        self.discount = parts["Discount"]
        self.delivery_fee = parts["Delivery fee"]
        self.tax = parts["Tax"]
        self.final_amount = bill.get_total()

    def to_text(self):
        """Plain-text invoice with every detail the brief asks for."""
        c, o = self.customer, self.order
        w = 86
        rows = [
            "FRESHMART GROCERY DELIVERY".center(w),
            "TAX INVOICE".center(w),
            "=" * w,
            f"Invoice No : {self.invoice_no:<30}Order ID   : {o.order_id}",
            f"Order Date : {o.placed_at:%Y-%m-%d %H:%M}{'':<14}Status     : {o.status()}",
            f"Delivery   : {o.delivery_date:%Y-%m-%d}, {o.time_slot}",
            "-" * w,
            "CUSTOMER DETAILS",
            f"Name       : {c.full_name}",
            f"NIC        : {c.nic}",
            f"Contact    : {c.contact_number}",
            f"Email      : {c.email}",
            f"Address    : {c.delivery_address}",
            "-" * w,
            f"{'Product ID':<11}{'Name':<26}{'Category':<22}{'Unit Price':>11}{'Qty':>5}{'Amount':>11}",
            "-" * w,
        ]
        for line in o.lines:
            rows.append(f"{line.product_id:<11}{line.product_name[:25]:<26}{line.category[:21]:<22}"
                        f"{line.unit_price:>11,.2f}{line.quantity:>5}{line.line_total():>11,.2f}")
        rows += [
            "-" * w,
            f"{'Product total':<60}{fmt(self.product_total):>26}",
            f"{'Discount applied':<60}{'- ' + fmt(self.discount):>26}",
            f"{'Delivery fee':<60}{'+ ' + fmt(self.delivery_fee):>26}",
            f"{'Tax added':<60}{'+ ' + fmt(self.tax):>26}",
            "=" * w,
            f"{'FINAL PAYABLE AMOUNT':<60}{fmt(self.final_amount):>26}",
            "=" * w,
            "Payment method: Cash on delivery",
        ]
        return "\n".join(rows)
