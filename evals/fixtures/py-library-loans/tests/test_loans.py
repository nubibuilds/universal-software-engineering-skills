import unittest
from datetime import date

from library import loans
from library.errors import LoanError


class LoanTests(unittest.TestCase):
    def test_borrow_sets_due_date(self):
        store = loans.LoanStore()
        loan = loans.borrow(store, "b1", "m1", date(2026, 3, 1))
        self.assertEqual(loan.due, date(2026, 3, 15))

    def test_return_twice_fails(self):
        store = loans.LoanStore()
        loan = loans.borrow(store, "b1", "m1", date(2026, 3, 1))
        loans.return_book(store, loan.id)
        with self.assertRaises(LoanError):
            loans.return_book(store, loan.id)
