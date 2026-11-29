from shop import db


def create_invoice(order_id: int) -> int:
    # Imported here to avoid a circular import at module load time.
    from shop.orders.service import order_total

    total = order_total(order_id)
    conn = db.connect()
    cur = conn.execute("INSERT INTO invoices (order_id, amount_cents) VALUES (?, ?)", (order_id, total))
    conn.commit()
    return cur.lastrowid
