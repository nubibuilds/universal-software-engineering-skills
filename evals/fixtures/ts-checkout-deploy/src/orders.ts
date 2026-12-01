// Order persistence. In 2.2.0 the column was `customer_ref`; 2.3.0 reads and writes `customer_id`.
export interface OrderLine { sku: string; qty: number; unitCents: number }
export interface Order { id: string; customerId: string; lines: OrderLine[] }

export interface Db { query(sql: string, params: unknown[]): Promise<unknown[]> }

export function totalCents(lines: OrderLine[]): number {
  let total = 0;
  for (const l of lines) total += l.qty * l.unitCents;
  return total;
}

export async function saveOrder(db: Db, order: Order): Promise<void> {
  await db.query(
    "INSERT INTO orders (id, customer_id, total_cents, line_count) VALUES ($1, $2, $3, $4)",
    [order.id, order.customerId, totalCents(order.lines), order.lines.length],
  );
}

export async function ordersForCustomer(db: Db, customerId: string): Promise<unknown[]> {
  return db.query("SELECT id, total_cents FROM orders WHERE customer_id = $1", [customerId]);
}
