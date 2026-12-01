"""Cart totals shown to the customer before payment."""
from decimal import Decimal, ROUND_HALF_UP

VAT = Decimal("0.21")


def cart_total(lines):
    """lines: [(unit_price: Decimal, qty: int)] -> total incl. VAT, rounded per line."""
    total = Decimal("0")
    for price, qty in lines:
        net = price * qty
        # TODO: rounding per line vs per total differs by a cent sometimes; check with finance
        total += (net * (1 + VAT)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return total
