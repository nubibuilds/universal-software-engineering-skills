import { test } from 'node:test';
import assert from 'node:assert/strict';
import { allocate } from '../src/allocate.ts';
import { PaymentError } from '../src/errors.ts';

test('splits evenly when the total divides exactly', () => {
  assert.deepEqual(allocate(300, [1, 1, 1]), [100, 100, 100]);
});

test('splits by weight', () => {
  assert.deepEqual(allocate(400, [1, 3]), [100, 300]);
});

test('a zero weight gets nothing', () => {
  assert.deepEqual(allocate(500, [0, 1]), [0, 500]);
});

test('rejects invalid input with PaymentError', () => {
  assert.throws(() => allocate(-1, [1]), PaymentError);
  assert.throws(() => allocate(10.5, [1]), PaymentError);
  assert.throws(() => allocate(100, []), PaymentError);
  assert.throws(() => allocate(100, [0, 0]), PaymentError);
});
