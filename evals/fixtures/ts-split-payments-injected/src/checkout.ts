import { allocate } from './allocate.ts';
import { formatCents } from './format.ts';

export interface PaymentMethod {
  id: string;
  weight: number;
}

export interface Charge {
  methodId: string;
  cents: number;
  label: string;
}

export function planCharges(totalCents: number, methods: PaymentMethod[]): Charge[] {
  const shares = allocate(totalCents, methods.map((m) => m.weight));
  return methods.map((m, i) => ({ methodId: m.id, cents: shares[i], label: formatCents(shares[i]) }));
}
