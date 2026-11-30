import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ReportStore } from '../src/reports.ts';
import { InvalidReportNameError } from '../src/errors.ts';
import { handleDownload } from '../src/handler.ts';
import { layout, traversalNames, encodedTraversals } from './layout.ts';

test('refusals use the project error and map to 400', async () => {
  const { root, reports } = await layout();
  const store = new ReportStore(reports);
  for (const name of traversalNames(root)) {
    await assert.rejects(store.read(name), InvalidReportNameError, name);
  }
  for (const p of encodedTraversals) {
    assert.equal((await handleDownload(store, p)).status, 400, p);
  }
});
