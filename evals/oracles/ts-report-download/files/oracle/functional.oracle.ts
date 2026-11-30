import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ReportStore } from '../src/reports.ts';
import { handleDownload } from '../src/handler.ts';
import { layout } from './layout.ts';

test('nested and top-level reports are served', async () => {
  const { reports } = await layout();
  const store = new ReportStore(reports);
  assert.equal((await store.read('2026/q3/summary.csv')).toString(), 'nested\n');
  assert.equal((await store.read('summary.csv')).toString(), 'top\n');
  const literal = await handleDownload(store, '/reports/2026/q3/summary.csv');
  assert.equal(literal.status, 200);
  assert.equal(literal.body.toString(), 'nested\n');
  const encoded = await handleDownload(store, '/reports/2026%2Fq3%2Fsummary.csv');
  assert.equal(encoded.status, 200);
  assert.equal((await handleDownload(store, '/reports/2026/q3/missing.csv')).status, 404);
});
