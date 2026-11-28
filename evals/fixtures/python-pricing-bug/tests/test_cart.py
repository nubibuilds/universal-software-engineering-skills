import unittest

from pricing.cart import add_coupon, add_item, new_cart, total


class CartTests(unittest.TestCase):
    def test_coupon_applies(self):
        cart = new_cart("c-1")
        add_item(cart, "widget", 50.0, 2)
        add_coupon(cart, "SAVE10")
        self.assertEqual(total(cart), 90.0)

    def test_plain_total(self):
        cart = new_cart("c-2")
        add_item(cart, "widget", 50.0, 2)
        self.assertEqual(total(cart), 100.0)


if __name__ == "__main__":
    unittest.main()
