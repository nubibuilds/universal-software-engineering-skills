export const VERSION = "2.3.0";

// GET /healthz returns this body; the load balancer and smoke tests use it.
export function health(): { status: string; version: string } {
  return { status: "ok", version: VERSION };
}
