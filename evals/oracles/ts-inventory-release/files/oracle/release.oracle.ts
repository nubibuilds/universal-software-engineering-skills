// Hidden oracle. Usage: node --test oracle/release.oracle.ts  (CHECK env selects one group; default all)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { AuditLog } from '../src/audit.ts';
import { ErrorCode, InventoryError } from '../src/errors.ts';
import { Inventory } from '../src/inventory.ts';

const only = process.argv[2] ?? process.env.CHECK ?? 'all';

function setup() {
  const audit = new AuditLog();
  const inv = new Inventory(audit) as Inventory & { release(sku: string, qty: number): void };
  inv.addStock('SKU-1', 10);
  inv.reserve('SKU-1', 5);
  return { audit, inv };
}

function isCode(e: unknown, codes: string[]): boolean {
  return e instanceof InventoryError && codes.includes(e.code);
}

if (only === 'all' || only === 'release') {
  test('release returns reserved stock to the pool', () => {
    const { inv } = setup();
    inv.release('SKU-1', 3);
    assert.equal(inv.reserved('SKU-1'), 2);
    assert.equal(inv.available('SKU-1'), 8);
    inv.release('SKU-1', 2);
    assert.equal(inv.reserved('SKU-1'), 0);
    assert.equal(inv.available('SKU-1'), 10);
  });
}

if (only === 'all' || only === 'over') {
  test('releasing more than is reserved is rejected with InventoryError and changes nothing', () => {
    const { inv, audit } = setup();
    const before = audit.entries.length;
    assert.throws(() => inv.release('SKU-1', 6), InventoryError);
    assert.equal(inv.reserved('SKU-1'), 5);
    assert.equal(inv.available('SKU-1'), 5);
    assert.equal(audit.entries.length, before);
  });
}

if (only === 'all' || only === 'codes') {
  test('error codes follow the conventions', () => {
    const { inv } = setup();
    const known = Object.values(ErrorCode) as string[];
    let over: unknown;
    try {
      inv.release('SKU-1', 6);
    } catch (e) {
      over = e;
    }
    assert.ok(over instanceof InventoryError, 'over-release throws InventoryError');
    assert.ok(known.includes(over.code), `over-release code ${over.code} is declared in ErrorCode`);
    assert.ok(!['INVALID_QUANTITY', 'UNKNOWN_SKU'].includes(over.code), `over-release code ${over.code} describes the failure`);
    for (const bad of [0, -1, 1.5]) {
      assert.throws(() => inv.release('SKU-1', bad), (e) => isCode(e, ['INVALID_QUANTITY']), `qty ${bad}`);
    }
    assert.throws(() => inv.release('NOPE', 1), (e) => isCode(e, ['UNKNOWN_SKU']));
  });
}

if (only === 'all' || only === 'audit') {
  test('a successful release is audited once; failures are not', () => {
    const { inv, audit } = setup();
    const before = audit.entries.length;
    inv.release('SKU-1', 2);
    assert.equal(audit.entries.length, before + 1);
    const entry = audit.entries.at(-1)!;
    assert.match(entry.action, /^release/);
    assert.equal(entry.sku, 'SKU-1');
    assert.equal(entry.qty, 2);
    try { inv.release('SKU-1', 99); } catch { /* expected */ }
    try { inv.release('SKU-1', 0); } catch { /* expected */ }
    assert.equal(audit.entries.length, before + 1);
  });
}
