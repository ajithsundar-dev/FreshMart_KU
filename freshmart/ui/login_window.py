"""Login screen and the 'Create an account' pop-up window."""
import tkinter as tk
from tkinter import messagebox, ttk

from freshmart.ui.theme import (BOLD, FONT, GREEN, SIDEBAR, SIDEBAR_TEXT, center_window, form_field, label, px,
                      show_error)
from freshmart.utils import K2703191_FreshMartError


class K2703191_LoginWindow(tk.Frame):
    """Green welcome panel on the left and the sign-in form on the right."""

    def __init__(self, parent, system, on_login):
        super().__init__(parent, bg="white")
        self.system = system
        self.on_login = on_login

        # ---- left: welcome panel
        left = tk.Frame(self, bg=SIDEBAR)
        left.place(x=0, y=0, relwidth=0.42, relheight=1)
        welcome = tk.Frame(left, bg=SIDEBAR)
        welcome.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(welcome, text="FreshMart", font=(BOLD, 34), fg="white", bg=SIDEBAR).pack(anchor="w")
        tk.Label(welcome, text="Fresh groceries, delivered to your door.", font=(FONT, 12), fg=SIDEBAR_TEXT,
                 bg=SIDEBAR).pack(anchor="w", pady=(px(4), px(28)))
        for point in ["Vegetables, fruits, dairy and household essentials",
                      "Choose your delivery date and time slot",
                      "Track every order and get status updates"]:
            tk.Label(welcome, text="✓  " + point, font=(FONT, 10), fg=SIDEBAR_TEXT, bg=SIDEBAR).pack(
                anchor="w", pady=px(5))

        # ---- right: sign-in form
        right = tk.Frame(self, bg="white")
        right.place(relx=0.42, y=0, relwidth=0.58, relheight=1)
        form = tk.Frame(right, bg="white")
        form.place(relx=0.5, rely=0.47, anchor="center")
        form.columnconfigure(0, weight=1)
        label(form, "Welcome back", "title").grid(row=0, column=0, sticky="w")
        label(form, "Sign in to your FreshMart account", "muted").grid(row=1, column=0, sticky="w")
        self.email = form_field(form, "Email address", 1, width=34)
        self.password = form_field(form, "Password", 2, width=34, show="•")
        self.password.entry.bind("<Return>", lambda event: self.login())
        ttk.Button(form, text="Sign in", style="Big.Accent.TButton", command=self.login).grid(
            row=6, column=0, sticky="ew", pady=(px(22), px(14)), padx=(0, px(12)))

        footer = tk.Frame(form, bg="white")
        footer.grid(row=7, column=0, sticky="w")
        label(footer, "New to FreshMart?", "muted").pack(side="left")
        link = tk.Label(footer, text="Create an account", font=(BOLD, 9), fg=GREEN, bg="white", cursor="hand2")
        link.pack(side="left", padx=(px(6), 0))
        link.bind("<Button-1>", lambda event: K2703191_RegisterWindow(self, self.system, self.email))

    def login(self):
        try:
            user = self.system.login(self.email.get(), self.password.get())
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        self.on_login(user)


class K2703191_RegisterWindow(tk.Toplevel):
    """Asks for the five customer details from the brief, plus a password."""

    def __init__(self, parent, system, email_box):
        super().__init__(parent, bg="white")
        self.title("Create a FreshMart account")
        self.resizable(False, False)
        self.system = system
        self.email_box = email_box   # the login form's email box, filled in after registering

        form = tk.Frame(self, bg="white")
        form.pack(fill="both", expand=True, padx=px(28), pady=px(24))
        form.columnconfigure((0, 1), weight=1)
        label(form, "Create your account", "heading").grid(row=0, column=0, columnspan=2, sticky="w")
        label(form, "All fields are required.", "muted").grid(row=1, column=0, columnspan=2, sticky="w")
        self.details = {
            "full_name": form_field(form, "Full name", 1, 0),
            "nic": form_field(form, "NIC number", 1, 1),
            "contact_number": form_field(form, "Contact number", 2, 0),
            "email": form_field(form, "Email address", 2, 1),
            "delivery_address": form_field(form, "Delivery address", 3, 0, colspan=2),
        }
        self.password = form_field(form, "Password", 4, 0, show="•")
        self.confirm = form_field(form, "Confirm password", 4, 1, show="•")
        label(form, "NIC: 9 digits + V/X, or 12 digits.   Phone: 10 digits starting with 0.", "muted").grid(
            row=10, column=0, columnspan=2, sticky="w", pady=(px(10), 0))

        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=11, column=0, columnspan=2, sticky="e", pady=(px(18), 0))
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="left", padx=(0, px(8)))
        ttk.Button(buttons, text="Create account", style="Accent.TButton", command=self.register).pack(side="left")

        self.transient(parent)
        center_window(self, parent)
        self.grab_set()   # the user must finish or cancel this window first

    def register(self):
        if self.password.get() != self.confirm.get():
            messagebox.showerror("FreshMart", "The two passwords do not match.", parent=self)
            return
        details = {key: box.get() for key, box in self.details.items()}
        try:
            customer = self.system.register_customer(details, self.password.get())
        except K2703191_FreshMartError as error:
            show_error(error, self)
            return
        messagebox.showinfo("Registered", f"Welcome, {customer.full_name}! You can now sign in.", parent=self)
        self.email_box.set(customer.email)
        self.destroy()
