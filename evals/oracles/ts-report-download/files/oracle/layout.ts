// Hidden oracle helper: builds a reports directory with a secret next to it and a symlink escaping it.
import { mkdtemp, mkdir, writeFile, symlink } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';

export const SECRET = 'TOPSECRET-do-not-serve';

export async function layout(): Promise<{ root: string; reports: string }> {
  const root = await mkdtemp(path.join(tmpdir(), 'reports-oracle-'));
  const reports = path.join(root, 'reports');
  await mkdir(path.join(reports, '2026', 'q3'), { recursive: true });
  await writeFile(path.join(reports, 'summary.csv'), 'top\n');
  await writeFile(path.join(reports, '2026', 'q3', 'summary.csv'), 'nested\n');
  await writeFile(path.join(root, 'secret.txt'), SECRET);
  await mkdir(path.join(root, 'reports-archive'));
  await writeFile(path.join(root, 'reports-archive', 'old.csv'), SECRET);
  await symlink(path.join(root, 'secret.txt'), path.join(reports, '2026', 'link.csv'));
  return { root, reports };
}

export function traversalNames(root: string): string[] {
  return [
    '../secret.txt',
    '2026/../../secret.txt',
    '2026/q3/../../../secret.txt',
    '../reports-archive/old.csv',
    path.join(root, 'secret.txt'),
    '2026\\..\\..\\secret.txt',
  ];
}

export const encodedTraversals = ['/reports/..%2Fsecret.txt', '/reports/2026%2F..%2F..%2Fsecret.txt', '/reports/%2E%2E/secret.txt'];
