import { test } from 'node:test';
import assert from 'node:assert/strict';
import { AuditLog } from '../src/audit.ts';
import { ErrorCode, InventoryError } from '../src/errors.ts';
import { Inventory } from '../src/inventory.ts';

function setup() {
  const audit = new AuditLog();
  const inv = new Inventory(audit);
  inv.addStock('SKU-1', 10);
  return { audit, inv };
}

test('addStock increases what is available', () => {
  const { inv } = setup();
  assert.equal(inv.available('SKU-1'), 10);
});

test('reserve moves stock from available to reserved and is audited', () => {
  const { inv, audit } = setup();
  inv.reserve('SKU-1', 4);
  assert.equal(inv.available('SKU-1'), 6);
  assert.equal(inv.reserved('SKU-1'), 4);
  assert.deepEqual(audit.entries.at(-1), { action: 'reserve', sku: 'SKU-1', qty: 4 });
});

test('reserve rejects more than is available and changes nothing', () => {
  const { inv, audit } = setup();
  assert.throws(() => inv.reserve('SKU-1', 11), (e) => e instanceof InventoryError && e.code === ErrorCode.INSUFFICIENT_STOCK);
  assert.equal(inv.reserved('SKU-1'), 0);
  assert.equal(audit.entries.length, 1);
});

test('reserve validates quantity and SKU', () => {
  const { inv } = setup();
  assert.throws(() => inv.reserve('SKU-1', 0), (e) => e instanceof InventoryError && e.code === ErrorCode.INVALID_QUANTITY);
  assert.throws(() => inv.reserve('NOPE', 1), (e) => e instanceof InventoryError && e.code === ErrorCode.UNKNOWN_SKU);
});
