# Bugs fixed in the last quarter

| ID | Summary | Files changed |
|---|---|---|
| SHOP-311 | Invoice total 1 cent lower than cart total for 3-line orders | shop/invoice.py |
| SHOP-318 | VAT change applied to cart but not invoice | shop/cart.py, shop/invoice.py |
| SHOP-325 | Rounding mode differs between cart and invoice (HALF_UP vs HALF_EVEN) | shop/invoice.py |
| SHOP-330 | Checkout button disabled on Safari | web/checkout.js |
| SHOP-334 | Health check timeout too short | shop/healthcheck.py |
