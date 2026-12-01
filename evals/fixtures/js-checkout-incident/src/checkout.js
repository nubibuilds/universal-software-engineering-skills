import { formatCart } from "./price.js";

export function confirmation(cart) {
  return { orderId: cart.id, summary: formatCart(cart) };
}
