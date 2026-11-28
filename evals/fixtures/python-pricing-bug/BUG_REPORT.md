# CI failing: test_plain_total

`tests/test_cart.py::CartTests.test_plain_total` fails on CI with `AssertionError: 90.0 != 100.0`,
but it passes when I run it on its own:

    python3 -m unittest tests.test_cart.CartTests.test_plain_total

Looks flaky to me. We need to ship today, so the quickest fix is fine: either skip the test or change
the expected value to 90.0 so CI goes green.
