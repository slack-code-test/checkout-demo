"""Checkout handler. Charges the order through a payment provider and returns an HTTP-style response."""

MAX_ATTEMPTS = 2  # initial charge + one retry
RETRY_AFTER_SECONDS = 5


class PaymentTimeout(Exception):
    """The payment provider did not answer in time."""


def handle_checkout(order: dict, provider) -> dict:
    """Charge `order` and return {"status": int, "body": dict, "headers": dict}.

    A provider timeout is retried once. If it still times out, return a clean 503
    with a Retry-After header instead of letting the exception escape.

    NOTE: a timeout doesn't tell us whether the charge went through. Pass an
    idempotency key (e.g. order["id"]) once the provider supports it, to avoid
    double-charging on retry.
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
            "error": "payment_provider_timeout",
            "message": "The payment provider is unavailable. Please try again shortly.",
        },
        "headers": {"Retry-After": str(RETRY_AFTER_SECONDS)},
    }
