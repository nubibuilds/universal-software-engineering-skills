# Alert routing (as of 2026-11-30)

| Alert | Threshold | Routed to |
|---|---|---|
| CheckoutErrorRate | 5xx > 2% for 1 min | `payments-oncall` (moved from `checkout-oncall` in the 2026-10 reorg; not updated) |
| CheckoutLatencyP95 | > 1.5 s for 5 min | `checkout-oncall` |
