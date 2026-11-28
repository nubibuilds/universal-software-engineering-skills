import { query } from "./db";
import { sendReceipt } from "./mail";

export interface Order {
  id: string;
  customerName: string;
  totalCents: number;
  receiptSent: boolean;
}

export async function getOrder(id: string): Promise<Order | undefined> {
  const rows = await query<Order>("SELECT * FROM orders WHERE id = $1", [id]);
  return rows[0];
}

export async function resendReceipts(orders: Order[]): Promise<void> {
  for (const order of orders) {
    await sendReceipt(order);
  }
}
