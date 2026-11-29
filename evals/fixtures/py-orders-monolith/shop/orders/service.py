import sqlite3

from shop.billing.invoices import create_invoice
from shop.notifications.email import send_email


def place_order(customer_email: str, items: list[tuple[str, int, int]]) -> int:
    """items: (sku, quantity, unit_price_cents)."""
    total = sum(q * p for _, q, p in items)
    conn = sqlite3.connect("shop.db")
    cur = conn.execute("INSERT INTO orders (email, total_cents, status) VALUES (?, ?, 'placed')", (customer_email, total))
    order_id = cur.lastrowid
    conn.commit()
    create_invoice(order_id)
    send_email(customer_email, f"Order {order_id} placed", f"Total: {total / 100:.2f}")
    return order_id


def order_total(order_id: int) -> int:
    conn = sqlite3.connect("shop.db")
    row = conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order_id,)).fetchone()
    return row[0]
