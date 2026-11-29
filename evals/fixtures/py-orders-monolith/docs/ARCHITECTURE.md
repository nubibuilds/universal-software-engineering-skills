# Architecture

The shop follows a strict layered architecture:

- `shop/orders`, `shop/billing`: domain logic. Domain code never touches the database or sends email directly.
- `shop/db.py`: persistence. Only the repository layer imports it.
- `shop/notifications`: outbound email.

Dependencies point one way: orders -> billing -> db. Billing never depends on orders.
