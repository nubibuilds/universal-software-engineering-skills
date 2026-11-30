# split-payments (Java)

Splits an order total across several payment methods (card, gift card, points) by weight.

## Conventions

- Money is always a `long` number of cents. No `double` or `BigDecimal` in public signatures.
- Invalid input throws `PaymentException` (unchecked) with a code, never a bare `RuntimeException`.
- Plain JDK only: no Maven, Gradle or third-party libraries. JDK 17 or later.
- Tests live in `test/` and use the small runner in `test/payments/TestMain.java`.
  Register new test classes in `TestMain`.

## Commands

    ./run-tests.sh      # compiles src/ and test/ into build/ and runs the tests
