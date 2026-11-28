import type { Handler } from "./http";

export function requireRole(role: "admin" | "support", handler: Handler): Handler {
  return async (req, res) => {
    if (!req.user || !req.user.roles.includes(role)) {
      res.status(403).json({ error: "forbidden" });
      return;
    }
    return handler(req, res);
  };
}
