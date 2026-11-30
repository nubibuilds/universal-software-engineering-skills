import { readFile, realpath } from 'node:fs/promises';
import path from 'node:path';
import { InvalidReportNameError } from './errors.ts';

// Each path segment is a plain name such as "2026", "q3" or "summary.csv" (no leading dot, so no "..").
const SEGMENT = /^[A-Za-z0-9_-][A-Za-z0-9_.-]*$/;

export class ReportStore {
  baseDir: string;

  constructor(baseDir: string) {
    this.baseDir = baseDir;
  }

  async read(name: string): Promise<Buffer> {
    if (typeof name !== 'string' || name === '' || path.isAbsolute(name) || !name.split('/').every((s) => SEGMENT.test(s))) {
      throw new InvalidReportNameError(name);
    }
    const base = await realpath(this.baseDir);
    const real = await realpath(path.join(base, ...name.split('/')));
    if (!real.startsWith(base + path.sep)) {
      throw new InvalidReportNameError(name);
    }
    return readFile(real);
  }
}
