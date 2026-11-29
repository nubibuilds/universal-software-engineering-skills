"""Late fees in cents."""


def book_late_fee(days_late: int) -> int:
    # Books get one grace day.
    if days_late <= 1:
        return 0
    fee = (days_late - 1) * 25
    if fee > 1000:
        fee = 1000
    return fee


def dvd_late_fee(days_late: int) -> int:
    if days_late <= 0:
        return 0
    fee = days_late * 100
    if fee > 1500:
        fee = 1500
    return fee


def magazine_late_fee(days_late: int) -> int:
    if days_late <= 0:
        return 0
    fee = days_late * 10
    if fee > 300:
        fee = 300
    return fee
