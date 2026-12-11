"""Administrator screen: products and inventory, and order status updates."""
import tkinter as tk
from tkinter import messagebox, ttk

from freshmart.ui.invoice_window import K2703191_InvoiceWindow
from freshmart.ui.sidebar_window import K2703191_SidebarWindow
from freshmart.ui.theme import (BACKGROUND, BLUE, GREEN, GREY, ORANGE, RED, card, clear_table, form_field, label,
                      make_table, px, selected_id, show_error, stat_tile)
from freshmart.utils import K2703191_FreshMartError, fmt

ORDER_STATUSES = ["Placed", "Out for Delivery", "Delivered", "Cancelled"]


class K2703191_AdminWindow(K2703191_SidebarWindow):

    def __init__(self, parent, system, admin, on_logout):
        super().__init__(parent, admin.email, "Administrator", on_logout)
        self.system = system
        self.build_products_page()
        self.build_orders_page()
        self.show_page("products")

    # ================================================================ products page
    def build_products_page(self):
        actions, body = self.add_page("products", "Products & Inventory", "Products & Inventory",
                                      "Add, edit and remove products and keep stock levels up to date.",
                                      on_show=self.refresh_products)
        tiles = tk.Frame(body, bg=BACKGROUND)
        tiles.pack(fill="x", pady=(0, px(14)))
        self.tiles = {"All": stat_tile(tiles, "Total products", BLUE),
                      "In Stock": stat_tile(tiles, "In stock", GREEN),
                      "Low Stock": stat_tile(tiles, "Low stock (1-10)", ORANGE),
                      "Out of Stock": stat_tile(tiles, "Out of stock", RED)}

        # product form on the right
        form_box, form = card(body, padding=18)
        form_box.configure(width=px(330))
        form_box.pack(side="right", fill="y", padx=(px(16), 0))
        form_box.pack_propagate(False)
        self.form_title = label(form, "Add a new product", "heading")
        self.form_title.pack(anchor="w")
        self.selected_label = label(form, "Product ID: (new)", "muted")
        self.selected_label.pack(anchor="w")
        self.selected_product = None   # product ID being edited, or None for a new product

        fields = tk.Frame(form, bg="white")
        fields.pack(fill="x")
        fields.columnconfigure((0, 1), weight=1)
        self.name_box = form_field(fields, "Product name", 0, 0, colspan=2)
        label(fields, "Category", "field").grid(row=2, column=0, sticky="w", pady=(px(8), px(3)))
        self.category_box = ttk.Combobox(fields, state="readonly", values=self.system.categories())
        self.category_box.grid(row=3, column=0, columnspan=2, sticky="ew", padx=(0, px(12)))
        self.price_box = form_field(fields, "Unit price (LKR)", 2, 0, width=10)
        self.qty_box = form_field(fields, "Stock quantity", 2, 1, width=10)
        label(form, "Status comes from the quantity: 0 = Out of Stock,\n1-10 = Low Stock, over 10 = In Stock.",
              "muted").pack(anchor="w", pady=(px(10), px(12)))

        buttons = tk.Frame(form, bg="white")
        buttons.pack(fill="x")
        buttons.columnconfigure((0, 1), weight=1, uniform="b")
        ttk.Button(buttons, text="Add as new product", style="Accent.TButton", command=self.add_product).grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, px(8)))
        ttk.Button(buttons, text="Save changes", command=self.update_product).grid(
            row=1, column=0, sticky="ew", padx=(0, px(4)), pady=(0, px(8)))
        ttk.Button(buttons, text="Update stock only", command=self.update_stock).grid(
            row=1, column=1, sticky="ew", padx=(px(4), 0), pady=(0, px(8)))
        ttk.Button(buttons, text="Remove", style="Danger.TButton", command=self.remove_product).grid(
            row=2, column=0, sticky="ew", padx=(0, px(4)))
        ttk.Button(buttons, text="Clear form", command=self.clear_form).grid(
            row=2, column=1, sticky="ew", padx=(px(4), 0))

        # product list on the left, with a category filter and a search box
        list_box, product_list = card(body, padding=14)
        list_box.pack(side="left", fill="both", expand=True)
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
        search_box = ttk.Entry(filters, textvariable=self.search_text, width=22)
        search_box.pack(side="left", padx=px(8))
        search_box.bind("<KeyRelease>", lambda event: self.refresh_products())
        self.count_label = label(filters, "", "muted")
        self.count_label.pack(side="right")

        frame, self.product_table = make_table(
            product_list, [("ID", 64, "center"), ("Name", 200, "w"), ("Category", 160, "w"),
                           ("Unit Price", 96, "e"), ("Stock", 64, "center"), ("Status", 120, "center")], height=8)
        frame.pack(fill="both", expand=True)
        self.product_table.bind("<<TreeviewSelect>>", self.fill_form)

    def refresh_products(self):
        clear_table(self.product_table)
        products = self.system.search_products(self.search_text.get(), self.category_filter.get())
        for p in products:
            status = p.stock_status()
            colour = {"Low Stock": "low", "Out of Stock": "out"}.get(status, "")
            self.product_table.insert("", "end", iid=p.product_id, tags=(colour,), values=(
                p.product_id, p.name, p.category, f"{p.unit_price:,.2f}", p.stock_qty, status))

        everything = self.system.products
        self.tiles["All"].configure(text=len(everything))
        for status in ("In Stock", "Low Stock", "Out of Stock"):
            self.tiles[status].configure(text=len([p for p in everything if p.stock_status() == status]))
        self.count_label.configure(text=f"Showing {len(products)} of {len(everything)}")

    def fill_form(self, event=None):
        """Copy the selected product into the form so it can be edited."""
        selection = self.product_table.selection()
        if not selection:
            return
        p = self.system.find_product(selection[0])
        self.selected_product = p.product_id
        self.form_title.configure(text="Edit product")
        self.selected_label.configure(text="Product ID: " + p.product_id)
        self.name_box.set(p.name)
        self.category_box.set(p.category)
        self.price_box.set(str(p.unit_price))
        self.qty_box.set(str(p.stock_qty))

    def form_details(self):
        return {"name": self.name_box.get(), "category": self.category_box.get(),
                "unit_price": self.price_box.get(), "stock_qty": self.qty_box.get()}

    def run_action(self, action, success_message):
        """Run a system action. Show any error, otherwise refresh the list and confirm."""
        try:
            action()
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return False
        self.refresh_products()
        messagebox.showinfo("FreshMart", success_message, parent=self)
        return True

    def add_product(self):
        if self.run_action(lambda: self.system.add_product(self.form_details()), "Product added."):
            self.clear_form()

    def update_product(self):
        if self.selected_product is None:
            messagebox.showinfo("FreshMart", "Select a product in the list first.", parent=self)
            return
        self.run_action(lambda: self.system.update_product(self.selected_product, self.form_details()),
                        "Product updated.")

    def update_stock(self):
        if self.selected_product is None:
            messagebox.showinfo("FreshMart", "Select a product in the list first.", parent=self)
            return
        self.run_action(lambda: self.system.update_stock(self.selected_product, self.qty_box.get()),
                        "Stock updated.")

    def remove_product(self):
        product_id = selected_id(self.product_table, "a product")
        if product_id and messagebox.askyesno("Remove product", f"Remove product {product_id}?", parent=self):
            if self.run_action(lambda: self.system.remove_product(product_id), "Product removed."):
                self.clear_form()

    def clear_form(self):
        self.selected_product = None
        self.form_title.configure(text="Add a new product")
        self.selected_label.configure(text="Product ID: (new)")
        for box in (self.name_box, self.price_box, self.qty_box):
            box.set("")
        self.category_box.set("")
        self.product_table.selection_remove(*self.product_table.selection())

    # ================================================================ orders page
    def build_orders_page(self):
        actions, body = self.add_page("orders", "Orders", "Orders",
                                      "Move orders through Placed, Out for Delivery and Delivered. "
                                      "Customers are notified at each step.", on_show=self.refresh_orders)
        ttk.Button(actions, text="View invoice", command=self.view_invoice).pack(side="left", padx=(0, px(8)))
        ttk.Button(actions, text="Move to next status", style="Accent.TButton",
                   command=self.advance_order).pack(side="left")

        tiles = tk.Frame(body, bg=BACKGROUND)
        tiles.pack(fill="x", pady=(0, px(14)))
        self.order_tiles = {}
        for status, colour in zip(ORDER_STATUSES, [BLUE, ORANGE, GREEN, GREY]):
            self.order_tiles[status] = stat_tile(tiles, status, colour)

        box, inner = card(body, padding=14)
        box.pack(fill="both", expand=True)
        filters = tk.Frame(inner, bg="white")
        filters.pack(fill="x", pady=(0, px(10)))
        label(filters, "Show", "field").pack(side="left")
        self.status_filter = ttk.Combobox(filters, state="readonly", width=20, values=["All"] + ORDER_STATUSES)
        self.status_filter.set("All")
        self.status_filter.pack(side="left", padx=px(8))
        self.status_filter.bind("<<ComboboxSelected>>", lambda event: self.refresh_orders())
        label(filters, "Tip: double-click an order to see its invoice.", "muted").pack(side="right")

        frame, self.order_table = make_table(
            inner, [("Order", 80, "center"), ("Customer", 190, "w"), ("Placed on", 130, "center"),
                    ("Delivery date", 110, "center"), ("Slot", 170, "center"), ("Final amount", 120, "e"),
                    ("Status", 130, "center")], height=8)
        frame.pack(fill="both", expand=True)
        self.order_table.bind("<Double-1>", lambda event: self.view_invoice())

    def refresh_orders(self):
        clear_table(self.order_table)
        orders = self.system.all_orders()
        for status, tile in self.order_tiles.items():
            tile.configure(text=len([o for o in orders if o.status() == status]))
        for o in orders:
            if self.status_filter.get() != "All" and o.status() != self.status_filter.get():
                continue
            customer = self.system.find_customer(o.customer_id)
            total = self.system.calculate_bill(o.lines).get_total()
            colour = "grey" if o.status() == "Cancelled" else ""
            self.order_table.insert("", "end", iid=o.order_id, tags=(colour,), values=(
                o.order_id, customer.full_name, f"{o.placed_at:%Y-%m-%d %H:%M}", o.delivery_date.isoformat(),
                o.time_slot, fmt(total), o.status()))

    def advance_order(self):
        order_id = selected_id(self.order_table, "an order")
        if not order_id:
            return
        try:
            order = self.system.advance_order(order_id)
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        self.refresh_orders()
        if self.order_table.exists(order_id):
            self.order_table.selection_set(order_id)
        messagebox.showinfo("FreshMart", f"Order {order_id} is now {order.status()}. "
                            "The customer has been notified.", parent=self)

    def view_invoice(self):
        order_id = selected_id(self.order_table, "an order")
        if order_id:
            K2703191_InvoiceWindow(self, self.system.create_invoice(self.system.find_order(order_id)))
