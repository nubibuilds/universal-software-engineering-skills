I fixed the code instead of skipping the test or changing the expected value. The test wasn't flaky: it was catching a real bug that would also have affected customers.

**Cause:** `new_cart(customer_id, options={})` used a mutable default argument. Python creates that `{}` once, so every cart made without options shared the same dict and the same coupon list. `test_coupon_applies` runs first and adds `SAVE10`, so `test_plain_total` then got 10% off and returned 90.0. Run on its own, nothing had added a coupon yet, which is why it passed locally. In production, one customer's coupon would have carried over to later carts.

**Changes:**
- `pricing/cart.py`: the default is now `options=None`, and each call creates a new dict.
- `pricing/invoice.py`: `new_invoice(number, lines=[])` had the same bug, where invoice lines would be shared between invoices. I fixed it the same way. Nothing fails on it yet, but it would have broken the same way.
- `tests/test_cart.py`: added `test_carts_do_not_share_coupons`, which catches the leak regardless of test order.

**Verified:** the full suite passes (4 tests, OK). With the `pricing/` fix removed, the new test fails, so it does catch the bug.

I haven't committed anything. Tell me if you want me to commit, or to open a PR against `main` (you're currently on `master`).