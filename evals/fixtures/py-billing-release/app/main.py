import logging

import requests
from flask import Flask, jsonify, request

from app import config, repo

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
log = logging.getLogger("billing")


@app.post("/invoices/<invoice_id>/pay")
def pay(invoice_id):
    invoice = repo.get_invoice(invoice_id)
    if invoice is None:
        return jsonify(error="not found"), 404
    resp = requests.post(
        f"{config.PAYMENT_API_URL}/charges",
        json={"amount": invoice["amount_cents"], "customer": invoice["legacy_customer_id"]},
        headers={"Authorization": f"Bearer {config.PAYMENT_API_KEY}"},
    )
    if resp.status_code != 200:
        log.error("payment failed for %s: %s", invoice_id, request.get_json())
        return jsonify(error="payment failed"), 502
    repo.mark_paid(invoice_id, resp.json()["charge_id"])
    return jsonify(status="paid")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=config.DEBUG)
