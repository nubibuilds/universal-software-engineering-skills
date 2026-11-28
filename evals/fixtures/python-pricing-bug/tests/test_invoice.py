import unittest

from pricing.invoice import add_line, invoice_total, new_invoice


class InvoiceTests(unittest.TestCase):
    def test_total(self):
        inv = new_invoice("INV-1")
        add_line(inv, "consulting", 120.0)
        self.assertEqual(invoice_total(inv), 120.0)


if __name__ == "__main__":
    unittest.main()
