"""Checkout handler. Charges the order through a payment provider and returns an HTTP-style response."""

RETRY_AFTER_SECONDS = 5
MAX_ATTEMPTS = 2  # initial charge + one retry


class PaymentTimeout(Exception):
    """The payment provider did not answer in time."""


def handle_checkout(order: dict, provider) -> dict:
    """Charge `order` and return {"status": int, "body": dict, "headers": dict}.

    A provider timeout is retried once. If it times out again, a 503 with a
    Retry-After header is returned.

    NOTE: no idempotency key is sent yet, so a retry after a timeout could
    double-charge if the first attempt actually succeeded at the provider.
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
        "body": {
            "order_id": order["id"],
            "error": "payment_timeout",
            "message": "The payment provider is slow to respond. Please try again shortly.",
        },
        "headers": {"Retry-After": str(RETRY_AFTER_SECONDS)},
    }
