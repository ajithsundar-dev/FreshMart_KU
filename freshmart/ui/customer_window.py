"""Customer screen: shop and basket, order history, inbox and account details."""
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from freshmart.models.order import TIME_SLOTS
from freshmart.patterns.builder import MAX_DAYS_AHEAD
from freshmart.ui.invoice_window import K2703191_InvoiceWindow
from freshmart.ui.sidebar_window import K2703191_SidebarWindow
from freshmart.ui.theme import BORDER, card, clear_table, form_field, label, make_table, px, selected_id, show_error
from freshmart.utils import K2703191_FreshMartError, fmt


class K2703191_CustomerWindow(K2703191_SidebarWindow):

    def __init__(self, parent, system, customer, on_logout):
        super().__init__(parent, customer.full_name, "Customer", on_logout)
        self.system = system
        self.customer = customer
        self.builder = system.new_order(customer)   # Builder pattern: the basket is an order being built
        self.build_shop_page()
        self.build_orders_page()
        self.build_inbox_page()
        self.build_account_page()
        self.refresh_inbox()
        self.show_page("shop")

    # ================================================================ shop page
    def build_shop_page(self):
        actions, body = self.add_page("shop", "Shop", "Shop",
                                      "Pick a product, choose a quantity and add it to your basket.",
                                      on_show=self.refresh_shop)
        basket_box, basket = card(body, padding=16)
        basket_box.configure(width=px(350))
        basket_box.pack(side="right", fill="y", padx=(px(16), 0))
        basket_box.pack_propagate(False)
        list_box, product_list = card(body, padding=14)
        list_box.pack(side="left", fill="both", expand=True)

        # ---- product list with filter and search
        filters = tk.Frame(product_list, bg="white")
        filters.pack(fill="x", pady=(0, px(10)))
        label(filters, "Category", "field").pack(side="left")
        self.category_filter = ttk.Combobox(filters, state="readonly", width=20,
                                            values=["All"] + self.system.categories())
        self.category_filter.set("All")
        self.category_filter.pack(side="left", padx=(px(8), px(18)))
        self.category_filter.bind("<<ComboboxSelected>>", lambda event: self.refresh_products())
        label(filters, "Search", "field").pack(side="left")
        self.search_text = tk.StringVar()
        search_box = ttk.Entry(filters, textvariable=self.search_text, width=20)
        search_box.pack(side="left", padx=px(8))
        search_box.bind("<KeyRelease>", lambda event: self.refresh_products())

        add_bar = tk.Frame(product_list, bg="white")
        add_bar.pack(side="bottom", fill="x", pady=(px(12), 0))
        label(add_bar, "Quantity", "field").pack(side="left")
        self.quantity = tk.IntVar(value=1)
        ttk.Spinbox(add_bar, from_=1, to=99, textvariable=self.quantity, width=5).pack(side="left", padx=px(8))
        ttk.Button(add_bar, text="Add to basket", style="Accent.TButton", command=self.add_to_basket).pack(
            side="left")
        label(add_bar, "Only In Stock items can be ordered. Tip: double-click to add one.", "muted").pack(
            side="right")

        frame, self.product_table = make_table(
            product_list, [("ID", 60, "center"), ("Name", 210, "w"), ("Category", 150, "w"),
                           ("Unit Price", 92, "e"), ("Status", 120, "center")], height=8)
        frame.pack(fill="both", expand=True)
        self.product_table.bind("<Double-1>", lambda event: self.add_to_basket())

        # ---- basket and checkout (packed from the bottom up so the button always stays visible)
        header = tk.Frame(basket, bg="white")
        header.pack(fill="x")
        label(header, "Your basket", "heading").pack(side="left")
        self.basket_count = label(header, "", "muted")
        self.basket_count.pack(side="right")

        ttk.Button(basket, text="Place order", style="Big.Accent.TButton", command=self.place_order).pack(
            side="bottom", fill="x", pady=(px(12), 0))

        totals = tk.Frame(basket, bg="white")
        totals.pack(side="bottom", fill="x")
        totals.columnconfigure(1, weight=1)
        self.bill_labels = {}
        for row, name in enumerate(["Product total", "Discount", "Delivery fee", "Tax"]):
            label(totals, name, "muted").grid(row=row, column=0, sticky="w", pady=px(1))
            self.bill_labels[name] = label(totals, "-")
            self.bill_labels[name].grid(row=row, column=1, sticky="e")
        tk.Frame(totals, bg=BORDER, height=1).grid(row=4, column=0, columnspan=2, sticky="ew", pady=px(8))
        label(totals, "To pay", "strong").grid(row=5, column=0, sticky="w")
        self.total_label = label(totals, "-", "total")
        self.total_label.grid(row=5, column=1, sticky="e")

        delivery = tk.Frame(basket, bg="white")
        delivery.pack(side="bottom", fill="x", pady=(0, px(12)))
        delivery.columnconfigure(0, weight=1)
        tk.Frame(delivery, bg=BORDER, height=1).grid(row=0, column=0, sticky="ew", pady=(0, px(4)))
        label(delivery, "Delivery date", "field").grid(row=1, column=0, sticky="w", pady=(px(6), px(3)))
        days = [date.today() + timedelta(days=n) for n in range(1, MAX_DAYS_AHEAD + 1)]
        self.date_box = ttk.Combobox(delivery, state="readonly", values=[f"{d.isoformat()} ({d:%a})" for d in days])
        self.date_box.grid(row=2, column=0, sticky="ew")
        label(delivery, "Time slot", "field").grid(row=3, column=0, sticky="w", pady=(px(8), px(3)))
        self.slot_box = ttk.Combobox(delivery, state="readonly", values=TIME_SLOTS)
        self.slot_box.grid(row=4, column=0, sticky="ew")

        ttk.Button(basket, text="Remove selected item", command=self.remove_from_basket).pack(
            side="bottom", fill="x", pady=(px(8), px(12)))
        frame, self.basket_table = make_table(basket, [("Item", 150, "w"), ("Qty", 44, "center"),
                                                       ("Amount", 90, "e")], height=3)
        frame.pack(fill="both", expand=True, pady=(px(10), 0))

    def refresh_shop(self):
        self.refresh_products()
        self.refresh_basket()

    def refresh_products(self):
        clear_table(self.product_table)
        for p in self.system.search_products(self.search_text.get(), self.category_filter.get()):
            status = p.stock_status()
            colour = {"Low Stock": "low", "Out of Stock": "out"}.get(status, "")
            self.product_table.insert("", "end", iid=p.product_id, tags=(colour,), values=(
                p.product_id, p.name, p.category, f"{p.unit_price:,.2f}", status))

    def add_to_basket(self):
        product_id = selected_id(self.product_table, "a product")
        if not product_id:
            return
        product = self.system.find_product(product_id)
        if not product.is_orderable():
            messagebox.showwarning("FreshMart", f"{product.name} is {product.stock_status()} "
                                   "and cannot be ordered right now.", parent=self)
            return
        try:
            quantity = int(self.quantity.get())
        except (tk.TclError, ValueError):
            quantity = 0
        if quantity < 1:
            messagebox.showwarning("FreshMart", "Quantity must be at least 1.", parent=self)
            return
        self.builder.add_item(product, quantity)
        self.refresh_basket()

    def remove_from_basket(self):
        product_id = selected_id(self.basket_table, "a basket item")
        if product_id:
            self.builder.remove_item(product_id)
            self.refresh_basket()

    def refresh_basket(self):
        """Show the basket and a live bill preview made with the Decorator pattern."""
        clear_table(self.basket_table)
        lines = self.builder.get_lines()
        for line in lines:
            self.basket_table.insert("", "end", iid=line.product_id,
                                     values=(line.product_name, line.quantity, f"{line.line_total():,.2f}"))
        if not lines:
            self.basket_count.configure(text="Empty")
            for name_label in self.bill_labels.values():
                name_label.configure(text="-")
            self.total_label.configure(text="-")
            return
        items = sum(line.quantity for line in lines)
        self.basket_count.configure(text=f"{items} item(s)")
        bill = self.system.calculate_bill(lines)
        parts = dict(bill.get_breakdown())
        signs = {"Product total": "", "Discount": "- ", "Delivery fee": "+ ", "Tax": "+ "}
        for name, name_label in self.bill_labels.items():
            name_label.configure(text=signs[name] + fmt(parts[name]))
        self.total_label.configure(text=fmt(bill.get_total()))

    def place_order(self):
        if self.date_box.get():
            self.builder.delivery_date(date.fromisoformat(self.date_box.get()[:10]))
        if self.slot_box.get():
            self.builder.time_slot(self.slot_box.get())
        try:
            order = self.system.place_order(self.builder)
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        # start a new, empty basket for the next order
        self.builder = self.system.new_order(self.customer)
        self.date_box.set("")
        self.slot_box.set("")
        self.refresh_shop()
        self.refresh_inbox()
        K2703191_InvoiceWindow(self, self.system.create_invoice(order))

    # ================================================================ my orders page
    def build_orders_page(self):
        actions, body = self.add_page("orders", "My Orders", "My Orders",
                                      "Orders can be cancelled only while their status is Placed.",
                                      on_show=self.refresh_orders)
        ttk.Button(actions, text="Cancel order", style="Danger.TButton", command=self.cancel_order).pack(
            side="left", padx=(0, px(8)))
        ttk.Button(actions, text="View invoice", style="Accent.TButton", command=self.view_invoice).pack(
            side="left")
        box, inner = card(body, padding=14)
        box.pack(fill="both", expand=True)
        label(inner, "Tip: double-click an order to see its invoice.", "muted").pack(anchor="w", pady=(0, px(10)))
        frame, self.order_table = make_table(
            inner, [("Order", 80, "center"), ("Placed on", 140, "center"), ("Delivery date", 110, "center"),
                    ("Slot", 170, "center"), ("Items", 60, "center"), ("Final amount", 130, "e"),
                    ("Status", 130, "center")], height=8)
        frame.pack(fill="both", expand=True)
        self.order_table.bind("<Double-1>", lambda event: self.view_invoice())

    def refresh_orders(self):
        clear_table(self.order_table)
        for o in self.system.orders_for(self.customer.user_id):
            total = self.system.calculate_bill(o.lines).get_total()
            colour = "grey" if o.status() == "Cancelled" else ""
            self.order_table.insert("", "end", iid=o.order_id, tags=(colour,), values=(
                o.order_id, f"{o.placed_at:%Y-%m-%d %H:%M}", o.delivery_date.isoformat(), o.time_slot,
                o.item_count(), fmt(total), o.status()))

    def cancel_order(self):
        order_id = selected_id(self.order_table, "an order")
        if not order_id or not messagebox.askyesno("Cancel order", f"Cancel order {order_id}?", parent=self):
            return
        try:
            self.system.cancel_order(order_id, self.customer)
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        self.refresh_orders()
        self.refresh_inbox()
        messagebox.showinfo("FreshMart", f"Order {order_id} has been cancelled.", parent=self)

    def view_invoice(self):
        order_id = selected_id(self.order_table, "an order")
        if order_id:
            K2703191_InvoiceWindow(self, self.system.create_invoice(self.system.find_order(order_id)))

    # ================================================================ inbox page
    def build_inbox_page(self):
        actions, body = self.add_page("inbox", "Inbox", "Inbox",
                                      "Updates about your orders. New messages are shown in bold.",
                                      on_show=self.refresh_inbox)
        ttk.Button(actions, text="Mark all as read", command=self.mark_all_read).pack(side="left")
        box, inner = card(body, padding=14)
        box.pack(fill="both", expand=True)
        frame, self.inbox_table = make_table(inner, [("Received", 150, "center"), ("Order", 80, "center"),
                                                     ("Message", 520, "w")], height=8)
        frame.pack(fill="both", expand=True)

    def refresh_inbox(self):
        clear_table(self.inbox_table)
        for n in self.system.inbox(self.customer.user_id):
            style = "" if n.is_read else "bold"
            self.inbox_table.insert("", "end", iid=n.notification_id, tags=(style,),
                                    values=(f"{n.created_at:%Y-%m-%d %H:%M}", n.order_id, n.message))
        self.set_count("inbox", self.system.unread_count(self.customer.user_id))

    def mark_all_read(self):
        self.system.mark_all_read(self.customer.user_id)
        self.refresh_inbox()

    # ================================================================ my account page
    def build_account_page(self):
        actions, body = self.add_page("account", "My Account", "My Account",
                                      "Keep your contact and delivery details up to date.")
        box, form = card(body, padding=24)
        box.pack(anchor="nw")
        form.columnconfigure((0, 1), weight=1, minsize=px(280))
        label(form, "Account details", "heading").grid(row=0, column=0, columnspan=2, sticky="w")
        c = self.customer
        nic = form_field(form, "NIC number (cannot be changed)", 1, 0)
        nic.set(c.nic)
        nic.entry.configure(state="disabled")
        self.profile = {"full_name": form_field(form, "Full name", 1, 1),
                        "contact_number": form_field(form, "Contact number", 2, 0),
                        "email": form_field(form, "Email address", 2, 1),
                        "delivery_address": form_field(form, "Delivery address", 3, 0, colspan=2)}
        for key, box_var in self.profile.items():
            box_var.set(getattr(c, key))
        self.new_password = form_field(form, "New password (leave blank to keep the current one)", 4, 0,
                                       show="•")
        tk.Frame(form, bg=BORDER, height=1).grid(row=10, column=0, columnspan=2, sticky="ew", pady=px(16))
        ttk.Button(form, text="Save changes", style="Accent.TButton", command=self.save_profile).grid(
            row=11, column=1, sticky="e", padx=(0, px(12)))

    def save_profile(self):
        changes = {key: box.get() for key, box in self.profile.items()}
        try:
            self.system.update_profile(self.customer, changes, self.new_password.get())
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        self.new_password.set("")
        messagebox.showinfo("FreshMart", "Your details have been updated.", parent=self)
