// 4.1.1: lines from saved carts created before 4.1.0 have no `price` object, only `unitCents`.
export function formatLine(line) {
  const price = line.price ?? { currency: "EUR", amountCents: line.unitCents };
  return `${line.qty} x ${price.currency} ${(price.amountCents / 100).toFixed(2)}`;
}
