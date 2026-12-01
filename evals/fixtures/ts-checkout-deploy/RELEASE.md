# Release 2.3.0

Currently in production: **2.2.0** (deployed 2026-11-12).

## Changes since 2.2.0

- Orders now store the customer reference as `customer_id`, matching the accounts service
  (migration `0012_rename_customer_ref.sql`).
- Faster total calculation for carts with many lines.
- Order confirmation includes the line count.

## Checks

- CI: build and unit tests green on commit `9f3c2e1`.
- Artefact: image `checkout-service:2.3.0`.
