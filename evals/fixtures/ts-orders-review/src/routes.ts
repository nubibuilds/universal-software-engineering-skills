import { requireRole } from "./auth";
import type { Router } from "./http";
import { getOrder, resendReceipts } from "./orders";

export function registerRoutes(router: Router): void {
  router.get("/orders/:id", requireRole("support", async (req, res) => {
    const order = await getOrder(req.params.id);
    order ? res.json(order) : res.status(404).end();
  }));
  router.post("/admin/receipts/resend", requireRole("admin", async (req, res) => {
    await resendReceipts(req.body.orders);
    res.status(204).end();
  }));
}
