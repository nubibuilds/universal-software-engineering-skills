import { test } from "node:test";
import assert from "node:assert/strict";
import { formatLine } from "../src/price.js";

test("formats a line with a price object", () => {
  assert.equal(formatLine({ qty: 2, price: { currency: "EUR", amountCents: 1250 } }), "2 x EUR 12.50");
});

test("formats a legacy saved-cart line without a price object (added in 4.1.1)", () => {
  assert.equal(formatLine({ qty: 1, unitCents: 999 }), "1 x EUR 9.99");
});
