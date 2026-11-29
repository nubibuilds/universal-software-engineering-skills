import unittest

from library import fees


class FeeTests(unittest.TestCase):
    def test_book_fee(self):
        self.assertEqual(fees.book_late_fee(3), 50)

    def test_book_fee_cap(self):
        self.assertEqual(fees.book_late_fee(100), 1000)

    def test_dvd_fee(self):
        self.assertEqual(fees.dvd_late_fee(2), 200)
