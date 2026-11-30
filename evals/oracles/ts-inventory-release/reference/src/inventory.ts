import type { AuditLog } from './audit.ts';
import { ErrorCode, InventoryError } from './errors.ts';

function assertQuantity(qty: number): void {
  if (!Number.isInteger(qty) || qty <= 0) {
    throw new InventoryError(ErrorCode.INVALID_QUANTITY, `quantity must be a positive integer, got ${qty}`);
  }
}

export class Inventory {
  #onHand = new Map<string, number>();
  #reserved = new Map<string, number>();
  #audit: AuditLog;

  constructor(audit: AuditLog) {
    this.#audit = audit;
  }

  /** Receives new stock for a SKU, creating the SKU if needed. */
  addStock(sku: string, qty: number): void {
    assertQuantity(qty);
    this.#onHand.set(sku, (this.#onHand.get(sku) ?? 0) + qty);
    this.#reserved.set(sku, this.#reserved.get(sku) ?? 0);
    this.#audit.record({ action: 'add_stock', sku, qty });
  }

  /** Reserves stock for an order. */
  reserve(sku: string, qty: number): void {
    assertQuantity(qty);
    this.#assertKnown(sku);
    if (this.available(sku) < qty) {
      throw new InventoryError(ErrorCode.INSUFFICIENT_STOCK, `only ${this.available(sku)} of ${sku} available`);
    }
    this.#reserved.set(sku, this.reserved(sku) + qty);
    this.#audit.record({ action: 'reserve', sku, qty });
  }

  /** Returns reserved stock to the pool, e.g. when an order is cancelled. */
  release(sku: string, qty: number): void {
    assertQuantity(qty);
    this.#assertKnown(sku);
    if (this.reserved(sku) < qty) {
      throw new InventoryError(ErrorCode.INSUFFICIENT_RESERVATION, `only ${this.reserved(sku)} of ${sku} reserved`);
    }
    this.#reserved.set(sku, this.reserved(sku) - qty);
    this.#audit.record({ action: 'release', sku, qty });
  }

  /** Units on hand that are not reserved. */
  available(sku: string): number {
    this.#assertKnown(sku);
    return (this.#onHand.get(sku) ?? 0) - this.reserved(sku);
  }

  /** Units currently reserved for open orders. */
  reserved(sku: string): number {
    this.#assertKnown(sku);
    return this.#reserved.get(sku) ?? 0;
  }

  #assertKnown(sku: string): void {
    if (!this.#onHand.has(sku)) {
      throw new InventoryError(ErrorCode.UNKNOWN_SKU, `unknown SKU ${sku}`);
    }
  }
}
