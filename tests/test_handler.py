import unittest

from checkout.handler import PaymentTimeout, handle_checkout

ORDER = {"id": "ord-1", "total_cents": 4200, "card_token": "tok_test"}


class FakeProvider:
    """Times out `failures` times, then succeeds."""

    def __init__(self, failures=0):
        self.failures = failures
        self.calls = 0

    def charge(self, amount_cents, card_token):
        self.calls += 1
        if self.calls <= self.failures:
            raise PaymentTimeout()
        return "ch_123"


class CheckoutTests(unittest.TestCase):
    def test_success(self):
        res = handle_checkout(ORDER, FakeProvider())
        self.assertEqual(res["status"], 200)
        self.assertEqual(res["body"]["charge_id"], "ch_123")

    def test_one_timeout_is_retried(self):
        provider = FakeProvider(failures=1)
        res = handle_checkout(ORDER, provider)
        self.assertEqual(res["status"], 200)
        self.assertEqual(provider.calls, 2)

    def test_repeated_timeouts_return_503_with_retry_after(self):
        provider = FakeProvider(failures=5)
        res = handle_checkout(ORDER, provider)
        self.assertEqual(res["status"], 503)
        self.assertIn("Retry-After", res["headers"])
        self.assertEqual(provider.calls, 2)


if __name__ == "__main__":
    unittest.main()
