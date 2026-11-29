import unittest

from library import dates


class LegacyDateTests(unittest.TestCase):
    def test_days_overdue_never_negative(self):
        from datetime import date
        self.assertEqual(dates.days_overdue(date(2026, 1, 10), date(2026, 1, 1)), 0)
