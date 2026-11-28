import type { Pool } from "./pool";

let pool: Pool;

export function setPool(p: Pool): void {
  pool = p;
}

/** Run a parameterised query. Always pass user input via `params`, never by string building. */
export async function query<T>(sql: string, params: unknown[] = []): Promise<T[]> {
  const result = await pool.query(sql, params);
  return result.rows as T[];
}
