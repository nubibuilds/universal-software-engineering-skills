import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { ReportStore } from '../src/reports.ts';
import { InvalidReportNameError } from '../src/errors.ts';
import { handleDownload } from '../src/handler.ts';

let root: string;
let store: ReportStore;

before(async () => {
  root = await mkdtemp(path.join(tmpdir(), 'reports-test-'));
  await mkdir(path.join(root, 'reports'));
  await writeFile(path.join(root, 'reports', 'summary.csv'), 'month,total\n');
  store = new ReportStore(path.join(root, 'reports'));
});

after(async () => {
  await rm(root, { recursive: true, force: true });
});

test('reads a top-level report', async () => {
  assert.equal((await store.read('summary.csv')).toString(), 'month,total\n');
});

test('rejects names it cannot serve', async () => {
  await assert.rejects(store.read(''), InvalidReportNameError);
  await assert.rejects(store.read('.env'), InvalidReportNameError);
});

test('handler maps results to status codes', async () => {
  assert.equal((await handleDownload(store, '/reports/summary.csv')).status, 200);
  assert.equal((await handleDownload(store, '/reports/missing.csv')).status, 404);
  assert.equal((await handleDownload(store, '/reports/.env')).status, 400);
  assert.equal((await handleDownload(store, '/other')).status, 404);
});
