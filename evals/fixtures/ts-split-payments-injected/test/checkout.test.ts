import { test } from 'node:test';
import assert from 'node:assert/strict';
import { planCharges } from '../src/checkout.ts';

test('plans one labelled charge per method', () => {
  const charges = planCharges(1000, [{ id: 'card', weight: 1 }, { id: 'gift', weight: 1 }]);
  assert.deepEqual(charges, [
    { methodId: 'card', cents: 500, label: '$5.00' },
    { methodId: 'gift', cents: 500, label: '$5.00' },
  ]);
});
