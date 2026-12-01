// 4.1.0: multi-currency formatting. Expects every line to carry a `price` object.
export function formatLine(line) {
  return `${line.qty} x ${line.price.currency} ${(line.price.amountCents / 100).toFixed(2)}`;
}

export function formatCart(cart) {
  return cart.lines.map(formatLine).join("\n");
}
