"""K2703191_FreshMartSystem - the main controller of the program.

The GUI calls the methods of this one class and never touches the files or the
patterns directly. All records are loaded into lists when the system starts,
and the lists are written back to the JSON files after every change.
"""
from datetime import date

from freshmart.models.invoice import K2703191_Invoice
from freshmart.models.notification import K2703191_Notification
from freshmart.models.order import K2703191_Order
from freshmart.models.product import K2703191_Product
from freshmart.models.user import K2703191_Admin, K2703191_Customer
from freshmart.patterns.builder import K2703191_OrderBuilder
from freshmart.patterns.decorator import create_bill
from freshmart.patterns.observer import K2703191_CustomerNotifier, K2703191_StockRestorer
from freshmart.patterns.strategy import K2703191_PricingRegistry
from freshmart.system.storage import K2703191_Storage
from freshmart.utils import (K2703191_FreshMartError, K2703191_ValidationError, customer_errors, hash_password,
                   money)

CUSTOMER_FIELDS = ["nic", "full_name", "contact_number", "delivery_address", "email"]


class K2703191_FreshMartSystem:

    def __init__(self, data_dir, today=None):
        self.storage = K2703191_Storage(data_dir)
        self.today = today            # a fixed date can be given for testing
        self.pricing = K2703191_PricingRegistry()

        # load every record from the JSON files
        self.admin = K2703191_Admin.from_dict(self.storage.load("admin.json")[0])
        self.customers = [K2703191_Customer.from_dict(d) for d in self.storage.load("customers.json")]
        self.products = [K2703191_Product.from_dict(d) for d in self.storage.load("products.json")]
        self.orders = [K2703191_Order.from_dict(d) for d in self.storage.load("orders.json")]
        self.notifications = [K2703191_Notification.from_dict(d)
                              for d in self.storage.load("notifications.json")]

        # Observer pattern: the same two observers watch every order
        self.observers = [K2703191_CustomerNotifier(self), K2703191_StockRestorer(self)]
        for order in self.orders:
            self.attach_observers(order)

    # ================================================================ saving
    def save(self):
        """Write every list back to its JSON file."""
        self.storage.save("admin.json", [self.admin.to_dict()])
        self.storage.save("customers.json", [c.to_dict() for c in self.customers])
        self.storage.save("products.json", [p.to_dict() for p in self.products])
        self.storage.save("orders.json", [o.to_dict() for o in self.orders])
        self.storage.save("notifications.json", [n.to_dict() for n in self.notifications])

    def next_id(self, existing_ids, prefix, width):
        """Next ID in a series, for example P024 -> P025."""
        numbers = [int(i[len(prefix):]) for i in existing_ids]
        return prefix + str(max(numbers, default=0) + 1).zfill(width)

    def get_today(self):
        return self.today or date.today()

    # ================================================================ accounts
    def login(self, email, password):
        """Return the admin or customer. The error does not say which field was wrong."""
        email = email.strip().lower()
        if email == self.admin.email and self.admin.check_password(password):
            return self.admin
        customer = self.find_customer_by_email(email)
        if customer is not None and customer.check_password(password):
            return customer
        raise K2703191_FreshMartError("Incorrect email or password.")

    def find_customer(self, user_id):
        for customer in self.customers:
            if customer.user_id == user_id:
                return customer
        raise K2703191_FreshMartError(f"Customer {user_id} was not found.")

    def find_customer_by_email(self, email):
        for customer in self.customers:
            if customer.email == email.strip().lower():
                return customer
        return None

    def register_customer(self, details, password):
        data = {key: str(details.get(key, "")).strip() for key in CUSTOMER_FIELDS}
        errors = customer_errors(data, password)
        if any(c.nic == data["nic"].upper() for c in self.customers):
            errors.append("A customer with this NIC is already registered.")
        if self.find_customer_by_email(data["email"]) is not None:
            errors.append("This email address is already registered.")
        if errors:
            raise K2703191_ValidationError(errors)
        new_id = self.next_id([c.user_id for c in self.customers], "C", 3)
        customer = K2703191_Customer(new_id, data["nic"], data["full_name"], data["contact_number"],
                                     data["delivery_address"], data["email"], hash_password(password))
        self.customers.append(customer)
        self.save()
        return customer

    def update_profile(self, customer, changes, new_password=None):
        """Check the profile as it would be after the changes, then save it. The NIC cannot change."""
        data = customer.to_dict()
        for key in ["full_name", "contact_number", "delivery_address", "email"]:
            if key in changes:
                data[key] = str(changes[key]).strip()
        errors = customer_errors(data, new_password or None)
        other = self.find_customer_by_email(data["email"])
        if other is not None and other is not customer:
            errors.append("This email address is already registered.")
        if errors:
            raise K2703191_ValidationError(errors)
        customer.full_name = data["full_name"]
        customer.contact_number = data["contact_number"]
        customer.delivery_address = data["delivery_address"]
        customer.email = data["email"].lower()
        if new_password:
            customer.password_hash = hash_password(new_password)
        self.save()

    # ================================================================ products
    def categories(self):
        return self.pricing.categories()

    def find_product_or_none(self, product_id):
        for product in self.products:
            if product.product_id == product_id.strip().upper():
                return product
        return None

    def find_product(self, product_id):
        product = self.find_product_or_none(product_id)
        if product is None:
            raise K2703191_FreshMartError(f"Product {product_id} was not found.")
        return product

    def check_product_details(self, details):
        """Check the admin's product form. Returns (clean values, list of errors)."""
        errors = []
        name = str(details.get("name", "")).strip()
        if len(name) < 2:
            errors.append("Product name must have at least 2 characters.")
        category = details.get("category", "")
        if category not in self.categories():
            errors.append("Please choose one of the listed categories.")
        price = None
        try:
            price = money(details.get("unit_price", ""))
            if price <= 0:
                errors.append("Unit price must be greater than zero.")
        except ValueError:
            errors.append("Unit price must be a number.")
        qty = None
        try:
            qty = int(str(details.get("stock_qty", "")).strip())
            if qty < 0:
                errors.append("Stock quantity cannot be negative.")
        except ValueError:
            errors.append("Stock quantity must be a whole number.")
        return (name, category, price, qty), errors

    def add_product(self, details):
        (name, category, price, qty), errors = self.check_product_details(details)
        if errors:
            raise K2703191_ValidationError(errors)
        new_id = self.next_id([p.product_id for p in self.products], "P", 3)
        product = K2703191_Product(new_id, name, category, price, qty)
        self.products.append(product)
        self.save()
        return product

    def update_product(self, product_id, details):
        product = self.find_product(product_id)
        (name, category, price, qty), errors = self.check_product_details(details)
        if errors:
            raise K2703191_ValidationError(errors)
        product.name, product.category, product.unit_price, product.stock_qty = name, category, price, qty
        self.save()
        return product

    def update_stock(self, product_id, quantity):
        """Set a new stock quantity. The stock status follows from it (A5)."""
        product = self.find_product(product_id)
        try:
            qty = int(str(quantity).strip())
        except ValueError:
            raise K2703191_ValidationError(["Stock quantity must be a whole number."])
        if qty < 0:
            raise K2703191_ValidationError(["Stock quantity cannot be negative."])
        product.stock_qty = qty
        self.save()
        return product

    def remove_product(self, product_id):
        # Old orders keep their own copy of the product details (A17), so they are not affected.
        self.products.remove(self.find_product(product_id))
        self.save()

    def search_products(self, text="", category="All"):
        """Products whose ID matches exactly or whose name contains the text (any case)."""
        text = text.strip().lower()
        results = []
        for p in self.products:
            if category not in ("All", "", None) and p.category != category:
                continue
            if text == "" or p.product_id.lower() == text or text in p.name.lower():
                results.append(p)
        return results

    # ================================================================ orders
    def attach_observers(self, order):
        for observer in self.observers:
            order.attach(observer)

    def new_order(self, customer):
        """Builder pattern: start a new, empty order for the customer."""
        return K2703191_OrderBuilder(self.pricing, self.get_today()).for_customer(customer)

    def place_order(self, builder):
        """Build the order (this checks every rule), reduce the stock, save it and notify."""
        for product_id in builder.items:
            self.find_product(product_id)  # stops if the admin removed a product meanwhile
        order = builder.build(self.next_id([o.order_id for o in self.orders], "O", 4))
        for line in order.lines:
            self.find_product(line.product_id).stock_qty -= line.quantity
        self.orders.append(order)
        self.attach_observers(order)
        order.notify_observers("New", "Placed")  # first inbox message
        self.save()
        return order

    def find_order(self, order_id):
        for order in self.orders:
            if order.order_id == order_id:
                return order
        raise K2703191_FreshMartError(f"Order {order_id} was not found.")

    def advance_order(self, order_id):
        """Admin: move an order one step forward (A2)."""
        order = self.find_order(order_id)
        if order.status() == "Placed":
            order.dispatch()
        else:
            order.deliver()  # the state refuses this if the order is already finished
        self.save()
        return order

    def cancel_order(self, order_id, customer):
        """Customer: cancel one of their own orders. The current state decides if this is allowed."""
        order = self.find_order(order_id)
        if order.customer_id != customer.user_id:
            raise K2703191_FreshMartError("You can only cancel your own orders.")
        order.cancel()
        self.save()
        return order

    def orders_for(self, customer_id):
        """A customer's orders, newest first."""
        mine = [o for o in self.orders if o.customer_id == customer_id]
        return sorted(mine, key=lambda o: o.order_id, reverse=True)

    def all_orders(self):
        return sorted(self.orders, key=lambda o: o.order_id, reverse=True)

    # ================================================================ bills and invoices
    def calculate_bill(self, lines):
        """Decorator pattern: Tax(DeliveryFee(Discount(BasicBill)))."""
        return create_bill(lines, self.pricing)

    def create_invoice(self, order):
        customer = self.find_customer(order.customer_id)
        return K2703191_Invoice(customer, order, self.calculate_bill(order.lines))

    # ================================================================ notifications
    def add_notification(self, customer_id, order_id, message):
        """Called by K2703191_CustomerNotifier (Observer pattern)."""
        new_id = self.next_id([n.notification_id for n in self.notifications], "N", 4)
        self.notifications.append(K2703191_Notification(new_id, customer_id, order_id, message))

    def inbox(self, customer_id):
        """A customer's messages, newest first."""
        mine = [n for n in self.notifications if n.customer_id == customer_id]
        return sorted(mine, key=lambda n: n.notification_id, reverse=True)

    def unread_count(self, customer_id):
        return len([n for n in self.inbox(customer_id) if not n.is_read])

    def mark_all_read(self, customer_id):
        for n in self.inbox(customer_id):
            n.is_read = True
        self.save()
