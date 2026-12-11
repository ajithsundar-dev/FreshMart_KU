# FreshMart Grocery Delivery System

FreshMart is a Python desktop grocery-delivery application with separate Administrator and Customer interfaces. It uses Tkinter for the GUI, object-oriented models, five design patterns and local JSON storage. It was written for Programming III (CI6115) Coursework 2.

**Author:** Ajithsundar Manoharan

**Kingston student ID:** K2703191

## Features

- Customer registration, sign-in, product search and browsing by category.
- Order placement with a delivery date and time slot, stock checks and order rules.
- Itemised bills with delivery fees, discounts and tax for each product category.
- Order history, cancellation of orders that are still Placed, and an in-app inbox of status notifications.
- Administrator product and stock management, and order processing from Placed to Out for Delivery and Delivered.
- Invoices that can be viewed and saved as text files.
- Salted password hashes and input validation for emails, phone numbers and NIC numbers.

All application classes use the `K2703191_` prefix.

## Design patterns

| Pattern | Where it is used |
| --- | --- |
| Builder | `K2703191_OrderBuilder` creates and validates orders |
| Observer | Order status changes send the customer a notification and return stock when an order is cancelled |
| Strategy | Each product category has its own delivery fee, minimum order, discount and tax |
| State | The order lifecycle: Placed, Out for Delivery, Delivered and Cancelled |
| Decorator | The bill is built in layers: products, discount, delivery fee and tax |

## Requirements

- Python 3.10 or newer with Tkinter installed.
- A graphical desktop for the application.
- VS Code is optional. The project uses only Python's standard library.

On Windows and macOS, the normal Python installer includes Tkinter. On Linux, install your distribution's Tkinter package (for example `python3-tk`) if it is not already available.

## Run the application

From the repository folder:

```sh
python app.py
```

The first launch creates sample products and accounts in the `data/` folder.

| Role | Email | Password |
| --- | --- | --- |
| Administrator | `admin@freshmart.lk` | `Admin@123` |
| Customer | `ajith@example.com` | `Demo@123` |

These are demonstration accounts. To go back to the original sample data, run:

```sh
python app.py --reset
```

Generated data files are excluded from Git.

A Windows launcher is also included: `Start_FreshMart.pyw` opens the application. It requires a working Python file association.

## VS Code

Open this repository folder, install the recommended Python extension and select your Python interpreter.

Run and Debug provides **Run FreshMart** and **Run FreshMart (reset sample data)**. The Testing panel is set up to find the unittest suite.

## Project structure

| Path | Responsibility |
| --- | --- |
| `app.py` | Application entry point |
| `freshmart/models/` | Users, products, orders and order lines, invoices and notifications |
| `freshmart/patterns/` | One file per design pattern: Builder, Observer, Strategy, State and Decorator |
| `freshmart/system/` | `K2703191_FreshMartSystem`, the controller that the GUI calls, and `K2703191_Storage` for the JSON files |
| `freshmart/ui/` | Login and registration, Administrator and Customer screens, invoice window and shared styles |
| `freshmart/utils.py` | Money rounding, password hashing, input checks and the custom exceptions |
| `freshmart/seed_data.py` | Creates the sample products and accounts |
| `tests/` | unittest files, one for each pattern plus the system and validator tests |
| `.vscode/` | Editor, debugger and extension recommendations |
| `data/` | Generated local records |

The GUI only calls `K2703191_FreshMartSystem`. The system class uses the models and patterns, and only `K2703191_Storage` reads and writes the JSON files.

## Tests

Run the 64 tests:

```sh
python -B -m unittest discover -s tests -t . -v
```

Each test has an ID (for example `BD05`) and a type (Normal, Boundary or Invalid) in its docstring, matching the test tables in the report. Tests use their own temporary data, so they never change the files in `data/`.

## Scope

FreshMart is a single-user local prototype. It does not take real payments and has no shared database. Records are stored in local JSON files, so it should be used with demonstration data.

The academic report is maintained separately from this source repository.
