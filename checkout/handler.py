"""Checkout handler. Charges the order through a payment provider and returns an HTTP-style response."""


class PaymentTimeout(Exception):
    """The payment provider did not answer in time."""


def handle_checkout(order: dict, provider) -> dict:
    """Charge `order` and return {"status": int, "body": dict, "headers": dict}."""
    charge_id = provider.charge(order["total_cents"], order["card_token"])
    return {
        "status": 200,
        "body": {"order_id": order["id"], "charge_id": charge_id},
        "headers": {},
    }
