"""Client for the acquiring gateway. In tests, replaced by a fake."""


class GatewayTimeout(Exception):
    pass


class CardDeclined(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class Gateway:
    def capture(self, card_number: str, cvv: str, amount_cents: int, currency: str) -> str:
        raise NotImplementedError("network client omitted from this repository")
