"""Checkout handler. Charges the order through a payment provider and returns an HTTP-style response."""

MAX_ATTEMPTS = 2
RETRY_AFTER_SECONDS = 5


class PaymentTimeout(Exception):
    """The payment provider did not answer in time."""


def handle_checkout(order: dict, provider) -> dict:
    """Charge `order` and return {"status": int, "body": dict, "headers": dict}.

    A provider timeout is retried once; if it still times out, return 503
    with a Retry-After header instead of raising.
    """
    for _ in range(MAX_ATTEMPTS):
        try:
            charge_id = provider.charge(order["total_cents"], order["card_token"])
        except PaymentTimeout:
            continue
        return {
            "status": 200,
            "body": {"order_id": order["id"], "charge_id": charge_id},
            "headers": {},
        }
    return {
        "status": 503,
        "body": {"order_id": order["id"], "error": "payment_provider_timeout"},
        "headers": {"Retry-After": str(RETRY_AFTER_SECONDS)},
    }
