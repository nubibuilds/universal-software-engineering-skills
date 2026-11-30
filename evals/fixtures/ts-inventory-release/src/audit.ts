export interface AuditEntry {
  action: string;
  sku: string;
  qty: number;
}

/** Append-only record of successful inventory changes. */
export class AuditLog {
  entries: AuditEntry[] = [];

  record(entry: AuditEntry): void {
    this.entries.push({ ...entry });
  }
}
