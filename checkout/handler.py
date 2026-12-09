"""Checkout handler. Charges the order through a payment provider and returns an HTTP-style response."""


class PaymentTimeout(Exception):
    """The payment provider did not answer in time."""


MAX_ATTEMPTS = 2  # initial try + one retry
RETRY_AFTER_SECONDS = 5


def handle_checkout(order: dict, provider) -> dict:
    """Charge `order` and return {"status": int, "body": dict, "headers": dict}."""
    # NOTE: no idempotency key is sent, so a retry after a timeout could
    # double-charge if the first attempt actually went through.
    charge_id = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            charge_id = provider.charge(order["total_cents"], order["card_token"])
            break
        except PaymentTimeout:
            if attempt == MAX_ATTEMPTS - 1:
                return {
                    "status": 503,
                    "body": {"error": "payment_timeout", "order_id": order["id"]},
                    "headers": {"Retry-After": str(RETRY_AFTER_SECONDS)},
                }
    return {
        "status": 200,
        "body": {"order_id": order["id"], "charge_id": charge_id},
        "headers": {},
    }
