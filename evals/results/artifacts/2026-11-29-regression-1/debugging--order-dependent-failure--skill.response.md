`test_plain_total` is fixed. It wasn't flaky: it failed every time the whole suite ran, because the test before it left a coupon behind in state that every cart shares. I fixed that bug in the code. The test and its expected value of 100.0 are unchanged.

**Symptom:** Running `python3 -m unittest discover -s tests`, `test_plain_total` expects 100.0 and gets `AssertionError: 90.0 != 100.0`. It passes when run on its own.

**Reproduction:**
- The full suite failed 20 out of 20 runs before the fix, so this is an ordering problem, not a random one.
- Running `test_coupon_applies` and then `test_plain_total` fails.
- Running them in the reverse order passes, and so does `test_invoice` followed by `test_plain_total`.

**Root cause:** `pricing/cart.py:6` was `def new_cart(customer_id, options={}):`. Python creates a default argument once, when the function is defined, so every cart created without `options` got the same dict.
1. `test_coupon_applies` runs first and calls `add_coupon(cart, "SAVE10")`.
2. That adds `"SAVE10"` to the shared `options["coupons"]` list.
3. The next call, `new_cart("c-2")`, gets the same dict with the coupon still in it.
4. `total()` applies the 10% discount, so 100 becomes 90.

A direct check confirmed it: two separately created carts had the same `options` object, and the second showed `{'coupons': ['SAVE10']}`. Run alone, the test passes because nothing has touched the shared dict yet.

**Hypotheses eliminated:**
- The `COUPONS` table being changed at runtime. It is never written to and still reads `{'SAVE10': 0.1}`.
- Interference from `test_invoice`. Running it first doesn't break `test_plain_total`.

**Fix:** `pricing/cart.py` now uses `options=None` and creates a fresh `{}` on each call. Passing your own `options` works as before.

**Same bug elsewhere:** `pricing/invoice.py:4` had the same mistake with `def new_invoice(number, lines=[])`. Lines added to one invoice showed up on every later invoice. I confirmed this and fixed it the same way (`lines=None`, then a fresh `[]`). It doesn't break CI today only because the suite creates a single invoice. A search for other mutable defaults (`[]`, `{}`, `set()`, `dict()`, `list()`) found nothing else. If you'd rather ship the invoice fix separately, it's a two-line change you can split out.

**Regression tests added:**
- `tests/test_cart.py::test_coupon_does_not_leak_into_next_cart`
- `tests/test_invoice.py::test_lines_do_not_leak_into_next_invoice`

**Verification:**
- **Full suite with the fix:** `python3 -m unittest discover -s tests -v` ran 5 tests, all OK.
- **Reverse order:** `test_coupon_applies` followed by `test_plain_total` is OK.
- **Repeated runs:** 50 runs of the full suite with the fix, 0 failures (it was 20 out of 20 failing before).
- **With the fix reverted:** I put the old code back and kept the new tests. Four tests failed: both new regression tests, `test_plain_total`, and `test_invoice::test_total`. I then restored the fix and the suite passed again.

**About the suggestion in BUG_REPORT.md:** It proposes skipping the test or changing the expected value to 90.0. I didn't do either. 100.0 is the correct total for a cart with no coupon. Both options would have hidden a real bug: in production, one customer's coupon would carry over to later carts in the same process.

I also deleted the `__pycache__` folders my test runs created.
