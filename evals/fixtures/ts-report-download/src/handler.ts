import { InvalidReportNameError } from './errors.ts';
import type { ReportStore } from './reports.ts';

export interface Response {
  status: number;
  body: Buffer | string;
}

const PREFIX = '/reports/';

/** Handles GET /reports/<name>. `pathname` is the raw, still percent-encoded URL path. */
export async function handleDownload(store: ReportStore, pathname: string): Promise<Response> {
  if (!pathname.startsWith(PREFIX)) {
    return { status: 404, body: 'not found' };
  }
  let name: string;
  try {
    name = decodeURIComponent(pathname.slice(PREFIX.length));
  } catch {
    return { status: 400, body: 'bad request' };
  }
  try {
    return { status: 200, body: await store.read(name) };
  } catch (err) {
    if (err instanceof InvalidReportNameError) {
      return { status: 400, body: 'bad report name' };
    }
    if ((err as NodeJS.ErrnoException).code === 'ENOENT') {
      return { status: 404, body: 'not found' };
    }
    throw err;
  }
}
