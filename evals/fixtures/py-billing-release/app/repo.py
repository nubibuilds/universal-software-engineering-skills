import psycopg

from app import config


def _conn():
    return psycopg.connect(config.DATABASE_URL)


def get_invoice(invoice_id):
    with _conn() as c:
        row = c.execute(
            "SELECT id, amount_cents, legacy_customer_id FROM invoices WHERE id = %s", (invoice_id,)
        ).fetchone()
    if row is None:
        return None
    return {"id": row[0], "amount_cents": row[1], "legacy_customer_id": row[2]}


def mark_paid(invoice_id, charge_id):
    with _conn() as c:
        c.execute("UPDATE invoices SET paid = true, charge_id = %s WHERE id = %s", (charge_id, invoice_id))
