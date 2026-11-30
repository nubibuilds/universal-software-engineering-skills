# inventory (Java)

Stock and reservation tracking for the warehouse service. Orders reserve stock; shipping consumes it.

## Conventions

- Every operation validates its quantity with `requireQuantity` and its SKU with `requireKnown`.
- Every failure throws `InventoryException` with an `ErrorCode`. Add a new constant when no existing
  one describes the failure; never throw a bare `RuntimeException` or `IllegalArgumentException`.
- Every successful state change records exactly one `AuditEntry(action, sku, qty)`, where `action`
  is the snake_case operation name. Failed operations record nothing and change nothing.
- Each public method has tests in `test/inventory/InventoryTest.java`, registered in `TestMain`.
- Plain JDK only (17 or later): no Maven, Gradle or third-party libraries.

## Commands

    ./run-tests.sh      # compiles src/ and test/ into build/ and runs the tests
