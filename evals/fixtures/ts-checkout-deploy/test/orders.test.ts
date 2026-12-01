import { test } from "node:test";
import assert from "node:assert/strict";
import { totalCents, saveOrder } from "../src/orders.ts";
import { health } from "../src/health.ts";

test("totalCents sums lines", () => {
  assert.equal(totalCents([{ sku: "a", qty: 2, unitCents: 150 }, { sku: "b", qty: 1, unitCents: 99 }]), 399);
});

test("saveOrder writes customer_id and line count", async () => {
  const calls: unknown[][] = [];
  await saveOrder({ query: async (_sql, p) => { calls.push(p); return []; } },
    { id: "o1", customerId: "c9", lines: [{ sku: "a", qty: 1, unitCents: 100 }] });
  assert.deepEqual(calls[0], ["o1", "c9", 100, 1]);
});

test("health reports version", () => {
  assert.deepEqual(health(), { status: "ok", version: "2.3.0" });
});
