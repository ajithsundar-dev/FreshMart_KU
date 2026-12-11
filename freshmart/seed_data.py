"""Create (or reset) the sample data in the data/ folder.

app.py runs this automatically the first time the program starts.
Run `python app.py --reset` to start again from a clean set of data.
"""
import os
import sys

from freshmart.models.product import K2703191_Product
from freshmart.models.user import K2703191_Admin, K2703191_Customer
from freshmart.system.storage import K2703191_Storage
from freshmart.utils import hash_password

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

ADMIN_EMAIL, ADMIN_PASSWORD = "admin@freshmart.lk", "Admin@123"
DEMO_EMAIL, DEMO_PASSWORD = "ajith@example.com", "Demo@123"

# name, category, unit price (LKR), stock quantity
PRODUCTS = [
    ("Carrots 1kg", "Vegetables", 480, 60), ("Leeks 500g", "Vegetables", 260, 45),
    ("Beans 500g", "Vegetables", 350, 40), ("Tomatoes 1kg", "Vegetables", 620, 8),
    ("Potatoes 1kg", "Vegetables", 390, 80), ("Cabbage (each)", "Vegetables", 300, 0),
    ("Bananas (Ambul) 1kg", "Fruits", 450, 50), ("Papaya (each)", "Fruits", 520, 25),
    ("Mangoes (TJC) 1kg", "Fruits", 1200, 30), ("Pineapple (each)", "Fruits", 650, 6),
    ("Red Apples 1kg", "Fruits", 1850, 20), ("Avocado 500g", "Fruits", 700, 0),
    ("Fresh Milk 1L", "Dairy", 590, 70), ("Yoghurt Cup 80g", "Dairy", 90, 150),
    ("Cheddar Cheese 200g", "Dairy", 1450, 25), ("Butter 200g", "Dairy", 1100, 9),
    ("Curd Pot 1L", "Dairy", 850, 35), ("Milk Powder 400g", "Dairy", 1300, 40),
    ("Dishwash Liquid 500ml", "Household Essentials", 650, 40),
    ("Laundry Powder 1kg", "Household Essentials", 1250, 30),
    ("Toilet Tissue 4 rolls", "Household Essentials", 780, 60),
    ("Floor Cleaner 1L", "Household Essentials", 950, 3),
    ("Garbage Bags 20 pack", "Household Essentials", 480, 45),
    ("Hand Wash 250ml", "Household Essentials", 560, 0),
]


def seed(data_dir=DATA_DIR):
    storage = K2703191_Storage(data_dir)
    admin = K2703191_Admin("A001", ADMIN_EMAIL, hash_password(ADMIN_PASSWORD))
    demo = K2703191_Customer("C001", "199012345678", "Ajith Manoharan", "0771234567",
                             "12 Galle Road, Colombo 03", DEMO_EMAIL, hash_password(DEMO_PASSWORD))
    products = []
    for number, (name, category, price, qty) in enumerate(PRODUCTS, start=1):
        products.append(K2703191_Product("P" + str(number).zfill(3), name, category, price, qty))

    storage.save("admin.json", [admin.to_dict()])
    storage.save("customers.json", [demo.to_dict()])
    storage.save("products.json", [p.to_dict() for p in products])
    storage.save("orders.json", [])
    storage.save("notifications.json", [])


if __name__ == "__main__":
    if "--yes" not in sys.argv:
        answer = input("This deletes all orders and customers. Continue? (y/n) ")
        if answer.lower() != "y":
            sys.exit("Cancelled.")
    seed()
    print("Sample data written to", DATA_DIR)
    print("Admin login :", ADMIN_EMAIL, "/", ADMIN_PASSWORD)
    print("Demo login  :", DEMO_EMAIL, "/", DEMO_PASSWORD)
