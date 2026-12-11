"""A message in the customer's inbox, created by the Observer pattern (A15)."""
from datetime import datetime


class K2703191_Notification:

    def __init__(self, notification_id, customer_id, order_id, message, created_at=None, is_read=False):
        self.notification_id = notification_id
        self.customer_id = customer_id
        self.order_id = order_id
        self.message = message
        self.created_at = created_at or datetime.now()
        self.is_read = is_read

    def to_dict(self):
        return {"notification_id": self.notification_id, "customer_id": self.customer_id,
                "order_id": self.order_id, "message": self.message,
                "created_at": self.created_at.isoformat(timespec="seconds"), "is_read": self.is_read}

    @staticmethod
    def from_dict(data):
        return K2703191_Notification(data["notification_id"], data["customer_id"], data["order_id"],
                                     data["message"], datetime.fromisoformat(data["created_at"]),
                                     data["is_read"])
