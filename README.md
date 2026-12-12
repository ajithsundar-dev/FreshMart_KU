# FreshMart Grocery Delivery System

FreshMart is a desktop grocery-delivery application written in Python. It has separate Administrator and Customer interfaces, a Tkinter GUI, an object-oriented model layer, five design patterns and local JSON storage. It was built for Programming III (CI6115) Coursework 2 at Kingston University.

| | |
| --- | --- |
| **Author** | Ajithsundar Manoharan |
| **Student ID** | K2703191 |
| **Language** | Python 3.10+ (tested on Python 3.14) |
| **Dependencies** | None outside the Python standard library |

## Features

**Customer**

- Register, sign in, search products and browse by category.
- Place an order with a delivery date and time slot. Stock and order rules are checked before the order is accepted.
- See an itemised bill with discounts, delivery fees and tax for each product category.
- View order history, cancel an order while it is still Placed, and read status updates in an in-app inbox.
- View and save invoices as text files.

**Administrator**

- Add, edit and remove products, and manage stock.
- Move orders from Placed to Out for Delivery and Delivered.

**Security and validation**

- Passwords are stored as salted hashes.
- Email addresses, phone numbers and NIC numbers are validated.

All application classes use the `K2703191_` prefix.

## Design patterns

| Pattern | Where it is used |
| --- | --- |
| Builder | `K2703191_OrderBuilder` creates and validates orders. |
| Observer | An order status change notifies the customer, and a cancellation returns the stock. |
| Strategy | Each product category has its own delivery fee, minimum order, discount and tax. |
| State | The order lifecycle: Placed, Out for Delivery, Delivered and Cancelled. |
| Decorator | The bill is built in layers: products, discount, delivery fee and tax. |

## Getting started

### 1. Get the code

```sh
git clone https://github.com/ajithsundar-dev/FreshMart_KU.git
cd FreshMart_KU
```

### 2. Check Python

Python 3.10 or newer with Tkinter is required. The standard installers for Windows and macOS include Tkinter. On Linux, install your distribution's Tkinter package (for example `python3-tk`).

No packages need to be installed.

### 3. Run the application

| Windows | macOS and Linux |
| --- | --- |
| `py app.py` | `python3 app.py` |

On Windows you can also double-click `Start_FreshMart.pyw`.

The first launch creates sample products and two demonstration accounts in the `data/` folder:

| Role | Email | Password |
| --- | --- | --- |
| Administrator | `admin@freshmart.lk` | `Admin@123` |
| Customer | `ajith@example.com` | `Demo@123` |

To restore the original sample data, run `py app.py --reset` (or `python3 app.py --reset`). Generated data files are not committed to Git.

## Running the tests

The project has 64 unittest tests:

```sh
py -B -m unittest discover -s tests -t . -v
```

On macOS and Linux, use `python3` instead of `py`.

Each test docstring gives a test ID (for example `BD05`) and a type (Normal, Boundary or Invalid). Tests use their own temporary data folder, so they never change the files in `data/`.

## Using VS Code

1. Open the project folder in VS Code. If you received the project as a zip, extract it first.
2. When VS Code asks whether you trust the authors of the files in this folder, choose **Yes, I trust the authors**. In Restricted Mode, Run and Debug, the Testing view and the Python extension are turned off.
3. Install the recommended extensions when prompted (Python and Pylance).
4. Select a Python 3.10+ interpreter.

The **Run and Debug** view has two configurations: **Run FreshMart** and **Run FreshMart (reset sample data)**. The **Testing** view finds the unittest suite automatically.

## Project structure

```text
FreshMart_KU/
├── app.py                  Application entry point
├── Start_FreshMart.pyw     Windows double-click launcher
├── freshmart/
│   ├── models/             Users, products, orders, invoices and notifications
│   ├── patterns/           Builder, Observer, Strategy, State and Decorator (one file each)
│   ├── system/             K2703191_FreshMartSystem controller and K2703191_Storage (JSON files)
│   ├── ui/                 Login, Administrator, Customer and invoice windows, shared theme
│   ├── utils.py            Money rounding, password hashing, input checks and custom exceptions
│   └── seed_data.py        Sample products and accounts
├── tests/                  One test file per pattern, plus system and validator tests
├── data/                   Local records, generated on the first run
└── .vscode/                Editor, debugger and extension settings
```

The GUI only talks to `K2703191_FreshMartSystem`. The system class uses the models and patterns, and only `K2703191_Storage` reads and writes the JSON files.

## Scope

FreshMart is a single-user local prototype for coursework. It does not take real payments and has no shared database. Use it with demonstration data only.
