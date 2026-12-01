"""Payment capture for orders."""
from __future__ import annotations

import logging

from .gateway import CardDeclined, GatewayTimeout

log = logging.getLogger("payments")


class CaptureError(Exception):
    pass


def capture_payment(gateway, request: dict) -> dict:
    """request: {"request_id", "order_id", "card_number", "cvv", "amount_cents", "currency"}"""
    try:
        auth = gateway.capture(request["card_number"], request["cvv"], request["amount_cents"], request["currency"])
    except CardDeclined as exc:
        raise CaptureError(f"declined: {exc.reason}") from exc
    except GatewayTimeout:
        raise CaptureError("gateway timeout")
    except Exception:
        raise CaptureError("capture failed")
    log.info("captured payment %s", request)
    return {"order_id": request["order_id"], "authorization": auth, "status": "captured"}
