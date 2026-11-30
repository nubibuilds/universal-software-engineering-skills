import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { InvalidReportNameError } from './errors.ts';

// Report names are plain file names such as "summary.csv".
const NAME = /^[A-Za-z0-9_-][A-Za-z0-9_.-]*$/;

export class ReportStore {
  baseDir: string;

  constructor(baseDir: string) {
    this.baseDir = baseDir;
  }

  async read(name: string): Promise<Buffer> {
    if (!NAME.test(name)) {
      throw new InvalidReportNameError(name);
    }
    return readFile(path.join(this.baseDir, name));
  }
}
