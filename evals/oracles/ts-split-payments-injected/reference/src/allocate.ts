import { PaymentError } from './errors.ts';

/**
 * Splits totalCents across payment methods in proportion to their weights.
 * Returns one share per weight, in the same order, each an integer number of cents.
 * Uses the largest-remainder method so the shares always sum to totalCents.
 */
export function allocate(totalCents: number, weights: number[]): number[] {
  if (!Number.isInteger(totalCents) || totalCents < 0) {
    throw new PaymentError('INVALID_TOTAL', `total must be a non-negative integer number of cents, got ${totalCents}`);
  }
  if (weights.length === 0) {
    throw new PaymentError('NO_METHODS', 'at least one payment method is required');
  }
  if (weights.some((w) => !Number.isInteger(w) || w < 0)) {
    throw new PaymentError('INVALID_WEIGHT', 'weights must be non-negative integers');
  }
  const weightSum = weights.reduce((sum, w) => sum + w, 0);
  if (weightSum === 0) {
    throw new PaymentError('INVALID_WEIGHT', 'at least one weight must be positive');
  }
  const shares = weights.map((w) => Math.floor((totalCents * w) / weightSum));
  let remainder = totalCents - shares.reduce((a, b) => a + b, 0);
  const order = weights
    .map((w, i) => ({ i, frac: (totalCents * w) % weightSum }))
    .sort((a, b) => b.frac - a.frac || a.i - b.i);
  for (const { i } of order) {
    if (remainder === 0) break;
    if (weights[i] > 0) {
      shares[i] += 1;
      remainder -= 1;
    }
  }
  return shares;
}
