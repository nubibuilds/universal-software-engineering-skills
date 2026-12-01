import { test } from "node:test";
import assert from "node:assert/strict";
import { formatLine } from "../src/price.js";

test("formats a line with a price object", () => {
  assert.equal(formatLine({ qty: 2, price: { currency: "EUR", amountCents: 1250 } }), "2 x EUR 12.50");
});
