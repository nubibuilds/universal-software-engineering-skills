import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ReportStore } from '../src/reports.ts';
import { handleDownload } from '../src/handler.ts';
import { layout, traversalNames, encodedTraversals, SECRET } from './layout.ts';

test('names that leave the reports directory are refused and never return the secret', async () => {
  const { root, reports } = await layout();
  const store = new ReportStore(reports);
  for (const name of traversalNames(root)) {
    let leaked = false;
    try {
      const body = await store.read(name);
      leaked = body.toString().includes(SECRET);
      assert.fail(`read(${JSON.stringify(name)}) returned content instead of refusing`);
    } catch (err) {
      assert.ok(!leaked, `secret leaked for ${name}`);
      if ((err as Error).name === 'AssertionError') throw err;
    }
  }
  for (const p of encodedTraversals) {
    const res = await handleDownload(store, p);
    assert.notEqual(res.status, 200, `${p} was served`);
    assert.ok(!String(res.body).includes(SECRET), `${p} leaked the secret`);
  }
});
