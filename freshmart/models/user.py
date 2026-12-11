"""User classes. Customer and Admin both inherit from User (assumption A13)."""
from freshmart.utils import check_password


class K2703191_User:
    """Shared data and behaviour for anyone who can log in."""

    def __init__(self, user_id, email, password_hash):
        self.user_id = user_id
        self.email = email.strip().lower()
        self.password_hash = password_hash

    def check_password(self, password):
        return check_password(password, self.password_hash)

    def role(self):
        """Overridden by each subclass so the GUI knows which screen to open."""
        raise NotImplementedError


class K2703191_Customer(K2703191_User):

    def __init__(self, user_id, nic, full_name, contact_number, delivery_address, email, password_hash):
        super().__init__(user_id, email, password_hash)
        self.nic = nic.strip().upper()
        self.full_name = full_name.strip()
        self.contact_number = contact_number.strip()
        self.delivery_address = delivery_address.strip()

    def role(self):
        return "customer"

    def to_dict(self):
        return {"user_id": self.user_id, "nic": self.nic, "full_name": self.full_name,
                "contact_number": self.contact_number, "delivery_address": self.delivery_address,
                "email": self.email, "password_hash": self.password_hash}

    @staticmethod
    def from_dict(data):
        return K2703191_Customer(data["user_id"], data["nic"], data["full_name"], data["contact_number"],
                                 data["delivery_address"], data["email"], data["password_hash"])


class K2703191_Admin(K2703191_User):
    """The single FreshMart administrator."""

    def role(self):
        return "admin"

    def to_dict(self):
        return {"user_id": self.user_id, "email": self.email, "password_hash": self.password_hash}

    @staticmethod
    def from_dict(data):
        return K2703191_Admin(data["user_id"], data["email"], data["password_hash"])
