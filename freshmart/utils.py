"""Small helper functions and the custom exceptions used by the whole system.

- money() and fmt() handle amounts. Decimal is used instead of float because
  float cannot store values such as 0.1 exactly (assumption A18).
- hash_password() and check_password() keep passwords out of the JSON files.
- The valid_...() functions check customer input (assumption A14).
"""
import hashlib
import re
import secrets
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


# ---------------------------------------------------------------- exceptions
class K2703191_FreshMartError(Exception):
    """Raised when the user asks for something the system does not allow."""


class K2703191_ValidationError(K2703191_FreshMartError):
    """Raised when input breaks one or more rules. All problems are kept in a list."""

    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class K2703191_InvalidTransitionError(K2703191_FreshMartError):
    """Raised when an order cannot move to the requested status (State pattern)."""


# ---------------------------------------------------------------- money
def money(value):
    """Turn a number or text into a Decimal rounded to 2 decimal places."""
    try:
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        raise ValueError(f"'{value}' is not a valid amount")


def fmt(value):
    """Format an amount for display, for example 'LKR 12,345.50'."""
    return f"LKR {money(value):,.2f}"


# ---------------------------------------------------------------- passwords
def hash_password(password, salt=None):
    """Return 'salt$hash'. PBKDF2 with a random salt comes with Python (hashlib)."""
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100000)
    return salt + "$" + digest.hex()


def check_password(password, stored):
    """Hash the typed password with the stored salt and compare the results."""
    if "$" not in stored:
        return False
    salt = stored.split("$")[0]
    return hash_password(password, salt) == stored


# ---------------------------------------------------------------- validation
def valid_nic(nic):
    """Old NIC: 9 digits and V or X. New NIC: 12 digits."""
    return re.fullmatch(r"\d{9}[VvXx]|\d{12}", nic.strip()) is not None


def valid_phone(phone):
    """10 digits starting with 0, for example 0771234567."""
    return re.fullmatch(r"0\d{9}", phone.strip()) is not None


def valid_email(email):
    return re.fullmatch(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", email.strip()) is not None


def customer_errors(details, password=None):
    """Return a list of problems with a customer's details (empty list = valid).

    The password is only checked when one is given, because it is optional
    when a customer updates their profile.
    """
    errors = []
    if not valid_nic(details.get("nic", "")):
        errors.append("NIC must be 9 digits followed by V or X, or 12 digits.")
    name = details.get("full_name", "").strip()
    if len(name) < 3 or not re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name):
        errors.append("Full name must contain at least 3 letters.")
    if not valid_phone(details.get("contact_number", "")):
        errors.append("Contact number must be 10 digits starting with 0.")
    if len(details.get("delivery_address", "").strip()) < 5:
        errors.append("Delivery address is too short.")
    if not valid_email(details.get("email", "")):
        errors.append("Email address is not valid.")
    if password is not None and len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    return errors
