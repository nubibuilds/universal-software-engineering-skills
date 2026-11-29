from datetime import date, timedelta

LOAN_PERIOD_DAYS = 14


def add_days(start: date, days: int) -> date:
    return start + timedelta(days=days)


def days_overdue(due: date, today: date) -> int:
    return max(0, (today - due).days)
