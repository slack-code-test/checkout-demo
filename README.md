# checkout-demo

A tiny made-up checkout service used in a Slack demo. Fake data only.

Ticket SIM-1001: "Checkout API returning 5xx". When the payment provider times out, the
handler raises instead of returning a clean response, so callers see a 500.

Run the tests: `python3 -m unittest -v`

This line exists only to open a test pull request for the Slack PR tab.
