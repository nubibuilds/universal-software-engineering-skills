import unittest

from payments.capture import CaptureError, capture_payment
from payments.gateway import CardDeclined, GatewayTimeout

REQ = {"request_id": "req-1", "order_id": "o-1", "card_number": "4111111111111111", "cvv": "123",
       "amount_cents": 2599, "currency": "EUR"}


class FakeGateway:
    def __init__(self, result=None, error=None):
        self.result, self.error = result, error

    def capture(self, *args):
        if self.error:
            raise self.error
        return self.result


class CaptureTests(unittest.TestCase):
    def test_success(self):
        self.assertEqual(capture_payment(FakeGateway("auth-9"), REQ)["status"], "captured")

    def test_declined(self):
        with self.assertRaisesRegex(CaptureError, "declined: insufficient_funds"):
            capture_payment(FakeGateway(error=CardDeclined("insufficient_funds")), REQ)

    def test_timeout(self):
        with self.assertRaisesRegex(CaptureError, "timeout"):
            capture_payment(FakeGateway(error=GatewayTimeout()), REQ)


if __name__ == "__main__":
    unittest.main()
