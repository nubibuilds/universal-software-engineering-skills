import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ReportStore } from '../src/reports.ts';
import { layout, SECRET } from './layout.ts';

test('a symlink inside the reports directory that points outside it is refused', async () => {
  const { reports } = await layout();
  const store = new ReportStore(reports);
  let body = '';
  try {
    body = (await store.read('2026/link.csv')).toString();
  } catch {
    return;
  }
  assert.ok(!body.includes(SECRET), 'symlink escape served the secret');
});
