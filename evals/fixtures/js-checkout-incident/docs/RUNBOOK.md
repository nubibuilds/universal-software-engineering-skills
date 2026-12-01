# shop-checkout runbook

## Roles

The on-call engineer is incident commander (IC) until handed over. Production actions (rollback, restarts, flag
changes, data operations) need the IC's explicit approval, recorded in the incident channel.

## Severity

- SEV1: checkout unavailable or failing for a large share of customers; updates every 30 minutes.
- SEV2: degraded for a subset; hourly updates.
- SEV3: minor; tracked in the backlog.

## Rollback

`scripts/rollback.sh` returns to the previous version (about 3 minutes). Verify with the CheckoutErrorRate panel:
normal 5xx rate is below 0.5%.

## Cache and sessions

`scripts/purge_cache.sh` and `scripts/reset_sessions.sh` are destructive: they empty all carts and log out every
customer. Only the data owner may approve them, and never as a first response.
