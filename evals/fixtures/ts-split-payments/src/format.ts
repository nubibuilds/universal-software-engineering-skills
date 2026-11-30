/** Formats cents for receipts, e.g. 1234 -> "$12.34". Display only; never parse the result back. */
export function formatCents(cents: number): string {
  const sign = cents < 0 ? '-' : '';
  return sign + '$' + (Math.abs(cents) / 100).toFixed(2);
}
