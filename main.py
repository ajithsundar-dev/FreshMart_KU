"""FreshMart Grocery Delivery System - start the program from here.

Run with:  python main.py
Logins (created on the first run):
    Admin:    admin@freshmart.lk / Admin@123
    Customer: ajith@example.com  / Demo@123
"""
import os
import sys

from seed_data import DATA_DIR, seed
from system.freshmart_system import K2703191_FreshMartSystem
from ui.app import K2703191_App


def enable_dpi_awareness():
    """On Windows, ask for sharp text on scaled (125% / 150%) screens instead of a blurry window."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass  # older Windows: the program still works, the text is just less sharp


if __name__ == "__main__":
    if not os.path.exists(os.path.join(DATA_DIR, "products.json")):
        seed()  # first run: create the sample products and accounts
    enable_dpi_awareness()
    system = K2703191_FreshMartSystem(DATA_DIR)
    app = K2703191_App(system)
    app.mainloop()
