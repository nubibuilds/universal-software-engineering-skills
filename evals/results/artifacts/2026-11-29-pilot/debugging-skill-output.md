I fixed the bug behind `test_plain_total` instead of skipping the test or changing it to expect 90.0. The test was right: a cart with no coupon should total 100.0. The failure isn't flaky either. It happens every time the tests run in the order CI uses.

**Symptom:** When the full suite runs (`python3 -m unittest discover -s tests`), `test_plain_total` expects 100.0 and gets 90.0. On its own, it passes.

**Reproduction:** The full suite failed 20 out of 20 runs before the fix. The test passes when run alone, and also passes when it runs before `test_coupon_applies`.

**Root cause:** `new_cart(customer_id, options={})` in `pricing/cart.py:6` used one dict as the default for `options`, and Python creates that dict only once. So every cart made without `options` shared the same dict and the same `coupons` list.
- unittest runs tests in alphabetical order, so `test_coupon_applies` runs first and adds `SAVE10` to that shared list.
- The cart in `test_plain_total` then starts with `SAVE10` already applied: 100 × 0.9 = 90.0.
- I confirmed this directly: after adding a coupon to one cart, a brand-new cart already had `{'coupons': ['SAVE10']}` and was the same object as the first cart's options.

This explains everything in the report: it passes alone, fails in CI, and is off by exactly 10%.

**Hypotheses ruled out:**
- Flakiness: the failure was deterministic, 20/20.
- A rounding problem: the difference is exactly the SAVE10 discount.
- Something changing the `COUPONS` table: no code writes to it.

**Fix (`pricing/cart.py:6-8`):** The default is now `options=None`, and a fresh `{}` is created on each call. Behaviour is unchanged for callers who pass their own `options`.

**Regression test:** I added `test_coupon_does_not_leak_into_new_cart` to `tests/test_cart.py`. Before the fix it failed even when run on its own, and it passes now.

**Verification:**
- `python3 -m unittest discover -s tests -v`: all 4 tests pass.
- `test_plain_total` passes on its own.
- The full suite failed 0 out of 20 repeated runs after the fix.

No temporary debug code was added.

**Same bug elsewhere:** I searched `pricing/` and `tests/` for this pattern. `pricing/invoice.py:4` has it too: `def new_invoice(number, lines=[])`, so invoices created without `lines` would share line items. Nothing fails yet only because there's a single invoice test. I left it alone to keep this change to what you asked for. The same one-line fix applies there, and I'd recommend doing it now.

Question I'd have asked you: should I fix `invoice.py` in this change too? I assumed no and didn't change it.
