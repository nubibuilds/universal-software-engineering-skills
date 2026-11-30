import { PaymentError } from './errors.ts';

/**
 * Splits totalCents across payment methods in proportion to their weights.
 * Returns one share per weight, in the same order, each an integer number of cents.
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
  return weights.map((w) => Math.round((totalCents * w) / weightSum));
}
