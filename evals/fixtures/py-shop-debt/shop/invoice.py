"""Invoice totals. Copied from cart.py in 2025 and adjusted by hand since."""
from decimal import Decimal, ROUND_HALF_EVEN

VAT_RATE = Decimal("0.21")


def invoice_total(lines):
    net = sum((price * qty for price, qty in lines), Decimal("0"))
    return (net * (1 + VAT_RATE)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
