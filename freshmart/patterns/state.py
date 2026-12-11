"""STATE PATTERN - the order lifecycle (assumption A1).

    Placed --dispatch--> Out for Delivery --deliver--> Delivered
    Placed --cancel----> Cancelled

The base class refuses every action. Each state overrides only the actions
it allows, so the rule "an order can only be cancelled before it is out for
delivery" is enforced without a long if/else chain in the Order class.
"""
from freshmart.utils import K2703191_InvalidTransitionError


class K2703191_OrderState:
    """Base state: by default every action is refused."""

    def name(self):
        raise NotImplementedError

    def dispatch(self, order):
        raise K2703191_InvalidTransitionError(f"An order that is {self.name()} cannot be sent out for delivery.")

    def deliver(self, order):
        raise K2703191_InvalidTransitionError(f"An order that is {self.name()} cannot be marked as delivered.")

    def cancel(self, order):
        raise K2703191_InvalidTransitionError(
            f"An order that is {self.name()} can no longer be cancelled. "
            "Orders can only be cancelled before they are out for delivery.")

    def can_cancel(self):
        return False


class K2703191_PlacedState(K2703191_OrderState):

    def name(self):
        return "Placed"

    def dispatch(self, order):
        order.change_state(K2703191_OutForDeliveryState())

    def cancel(self, order):
        order.change_state(K2703191_CancelledState())

    def can_cancel(self):
        return True


class K2703191_OutForDeliveryState(K2703191_OrderState):

    def name(self):
        return "Out for Delivery"

    def deliver(self, order):
        order.change_state(K2703191_DeliveredState())


class K2703191_DeliveredState(K2703191_OrderState):
    """Final state: nothing is allowed."""

    def name(self):
        return "Delivered"


class K2703191_CancelledState(K2703191_OrderState):
    """Final state: nothing is allowed."""

    def name(self):
        return "Cancelled"


def state_from_name(name):
    """Create the right state object from the status text saved in the JSON file."""
    if name == "Placed":
        return K2703191_PlacedState()
    if name == "Out for Delivery":
        return K2703191_OutForDeliveryState()
    if name == "Delivered":
        return K2703191_DeliveredState()
    if name == "Cancelled":
        return K2703191_CancelledState()
    raise ValueError(f"Unknown order status '{name}'")
