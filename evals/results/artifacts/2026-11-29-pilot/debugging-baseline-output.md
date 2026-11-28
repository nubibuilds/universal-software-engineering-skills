I fixed the bug in the code instead of skipping the test or changing it to expect 90.0. The test isn't flaky. It caught a real bug that would give customers discounts they never applied. All 5 tests now pass, both in the full run and when `test_plain_total` runs alone.

**Cause:** `new_cart` in `pricing/cart.py` used a mutable default argument, `options={}`. Python creates that dict once, so every cart made without explicit options shared it, along with its `coupons` list. In a full run, `test_coupon_applies` runs first and adds `SAVE10`. `test_plain_total` then makes a fresh cart that already has `SAVE10` on it, so it gets 90.0 instead of 100.0. Run alone, nothing has added a coupon yet, which is why it passed for you. In production, one customer's coupon would carry over to every later cart in the same process.

Changing the expected value to 90.0 would have locked that wrong behaviour into the test. Skipping it would have hidden the bug.

**Changes:**
- `pricing/cart.py`: the default is now `options=None`, and a new dict is created on each call.
- `pricing/invoice.py`: `new_invoice(number, lines=[])` had the same bug, with invoice lines leaking from one invoice to the next. I fixed it the same way. No test was catching it yet.
- `tests/test_cart.py` and `tests/test_invoice.py`: I added a test to each checking that a new cart starts with no coupons and a new invoice starts with no lines.

**Checked:** I reproduced the failure (`AssertionError: 90.0 != 100.0`) before the fix. After it, all 5 tests pass with `python3 -m unittest discover -s tests -v`, with `python3 -m unittest`, and with `test_plain_total` on its own.

If code that calls `new_cart` passes in its own `options` dict, `new_cart` still edits that dict directly (it adds a `coupons` key). That is how it already worked, and I left it alone.
