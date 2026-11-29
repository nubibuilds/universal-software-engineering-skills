# inventory

Stock and reservation tracking for the warehouse service. Orders reserve stock; shipping consumes it.

## Conventions

- Every operation validates its quantity with `assertQuantity` and its SKU with `#assertKnown`.
- Every failure throws `InventoryError` with a code from `ErrorCode` (`src/errors.ts`).
  Add a new code when no existing one describes the failure; never throw a bare `Error`.
- Every successful state change records exactly one audit entry `{ action, sku, qty }`, where
  `action` is the snake_case operation name. Failed operations record nothing and change nothing.
- Each public method has tests in `test/inventory.test.ts`.
- No runtime or development dependencies. TypeScript runs on Node's type stripping, so avoid
  enums, namespaces and parameter properties.

## Commands

    npm test        # runs node --test (Node 22.18 or later)
