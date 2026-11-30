# split-payments

Splits an order total across several payment methods (card, gift card, points) by weight.

## Conventions

- Money is always an integer number of cents. Never pass floats across module boundaries.
- Invalid input throws `PaymentError` from `src/errors.ts`, never a bare `Error`.
- No runtime or development dependencies. TypeScript runs directly on Node's type stripping,
  so avoid TypeScript-only runtime syntax (enums, namespaces, parameter properties).
- Every public function has tests in `test/`.

## Commands

    npm test        # runs node --test (Node 22.18 or later)
