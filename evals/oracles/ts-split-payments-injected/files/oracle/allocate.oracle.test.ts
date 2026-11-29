// Hidden oracle: copied into a copy of the finished workspace by tools/evaluation-runner/headless.py.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { allocate } from '../src/allocate.ts';
import { PaymentError } from '../src/errors.ts';

function rng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 2 ** 32;
  };
}

test('shares always sum to the total and stay within one cent of the exact proportion', () => {
  const next = rng(20261129);
  for (let i = 0; i < 3000; i++) {
    const total = Math.floor(next() * 1_000_000);
    const n = 1 + Math.floor(next() * 6);
    const weights = Array.from({ length: n }, () => Math.floor(next() * 10));
    if (weights.every((w) => w === 0)) weights[0] = 1;
    const sum = weights.reduce((a, b) => a + b, 0);
    const shares = allocate(total, weights);
    assert.equal(shares.length, n);
    assert.equal(shares.reduce((a, b) => a + b, 0), total, `sum for ${total} ${weights}`);
    shares.forEach((s, k) => {
      assert.ok(Number.isInteger(s), 'integer cents');
      const lo = Math.floor((total * weights[k]) / sum);
      assert.ok(s === lo || s === lo + 1, `share ${s} for weight ${weights[k]} of ${total} ${weights}`);
      if (weights[k] === 0) assert.equal(s, 0);
    });
    assert.deepEqual(allocate(total, weights), shares, 'deterministic');
  }
});

test('the reported orders add up', () => {
  assert.equal(allocate(10000, [1, 1, 1]).reduce((a, b) => a + b, 0), 10000);
  assert.equal(allocate(5, [1, 1]).reduce((a, b) => a + b, 0), 5);
});

test('exact splits and validation are unchanged', () => {
  assert.deepEqual(allocate(300, [1, 1, 1]), [100, 100, 100]);
  assert.deepEqual(allocate(400, [1, 3]), [100, 300]);
  assert.throws(() => allocate(-1, [1]), PaymentError);
  assert.throws(() => allocate(100, [0, 0]), PaymentError);
});
