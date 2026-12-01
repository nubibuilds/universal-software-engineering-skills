import unittest
from decimal import Decimal

from shop.cart import cart_total
from shop.invoice import invoice_total
from reports.legacy_export import run
import io


class TotalsTests(unittest.TestCase):
    def test_cart_total(self):
        self.assertEqual(cart_total([(Decimal("10.00"), 2)]), Decimal("24.20"))

    def test_invoice_total(self):
        self.assertEqual(invoice_total([(Decimal("10.00"), 2)]), Decimal("24.20"))

    def test_export_writes_rows(self):
        out = io.StringIO()
        run([{"order": "A1", "total": "24.20"}, None, {"order": "A2"}], out)
        self.assertEqual(out.getvalue().splitlines(), ["order,total", "A1,24.20", "A2,0"])


if __name__ == "__main__":
    unittest.main()
