# Production deploy history (UTC)

| Time | Version | By | Strategy | Notes |
|---|---|---|---|---|
| 2026-11-28 14:02 | 4.0.2 | ci | rolling, all pods | config only |
| 2026-11-30 01:55 | 4.1.0 | ci (scheduled) | rolling, all pods | new price formatter for multi-currency carts |
| 2026-11-30 02:34 | 4.0.2 | on-call (rollback) | rolling, all pods | rollback |
| 2026-11-30 10:20 | 4.1.1 | ci | rolling, all pods | formatter handles lines without a price object |
