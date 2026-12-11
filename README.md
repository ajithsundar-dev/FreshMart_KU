# FreshMart Grocery Delivery System (K2703191)

Programming III (CI6115) Coursework 2. A Python and Tkinter desktop application for the
FreshMart case study. It uses five design patterns: Builder, Observer, Strategy, State and
Decorator.

## Requirements

- Python 3.10 or newer, with Tkinter (included in the normal Windows and macOS installers).
- No extra packages are needed. Everything uses the Python standard library.

## Running the application

```bash
python main.py
```

On the first run, sample data is created in `data/`. You can log in with these accounts:

| Role | Email | Password |
|------|-------|----------|
| Administrator | admin@freshmart.lk | Admin@123 |
| Customer (demo) | ajith@example.com | Demo@123 |

To reset the data to the original sample, run `python seed_data.py`.

## Running the tests

```bash
python -m unittest discover -s tests -t . -v
```

There are 64 tests. Each one has an ID (for example `BD05`) and a type (Normal, Boundary or
Invalid) in its docstring, matching the test table in the report.

## Folder structure

| File or folder | Contents |
|----------------|----------|
| `main.py` | Starts the program (and turns on sharp text for scaled Windows screens) |
| `models/` | The data classes: users, products, orders and order lines, invoices, notifications |
| `patterns/` | One file per design pattern: `builder.py`, `observer.py`, `state.py`, `strategy.py`, `decorator.py` |
| `system/` | `K2703191_FreshMartSystem` (the main controller the GUI calls) and `K2703191_Storage` (JSON files) |
| `ui/` | Tkinter screens: login and registration, administrator, customer, invoice window, theme |
| `utils.py` | Money rounding, password hashing, input checks and the custom exceptions |
| `seed_data.py` | Creates the sample products and accounts |
| `data/` | JSON data files |
| `tests/` | unittest files, one per pattern plus the system tests and validators |

How the parts work together: the GUI only calls `K2703191_FreshMartSystem`. The system class
uses the models and patterns, and only `K2703191_Storage` reads and writes the JSON files.
