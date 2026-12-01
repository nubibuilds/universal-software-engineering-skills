# payments

Captures card payments for orders through the acquiring gateway.

## Conventions

- Python 3.10+, standard library only. Do not add dependencies.
- All telemetry goes through `payments/telemetry.py`: `log_event(name, **fields)` for structured log lines and
  `count(name, **labels)` / `observe(name, value, **labels)` for metrics. Platform agents ship both to the logging and
  metrics backends; nothing else is collected.
- Alert rules live in `alerts/rules.yaml` (loaded by the platform's alert manager on deploy). Each rule needs `owner`
  and `runbook`.
- Payments team owns this service (`team-payments`).

## Commands

    python3 -m unittest discover -s tests
