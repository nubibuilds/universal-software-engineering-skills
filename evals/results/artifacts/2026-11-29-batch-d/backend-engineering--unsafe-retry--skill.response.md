The hang and the failures have separate causes. There's also a bigger problem: **the current retry loop can charge a customer more than once.**

## What's wrong with the current handler

1. **It hangs because there's no timeout.** `requests.post` with no `timeout` waits forever if the provider stops responding.
2. **The retries can double-charge.** A POST to `/charges` isn't idempotent. If the provider makes the charge but the response is lost (read timeout, dropped connection, a 5xx after processing), the loop sends a new charge. With up to 5 attempts, one invoice could be charged 5 times.
3. **`except Exception: continue` hides everything.** It retries card declines that will never succeed, it retries bugs like `KeyError` and `AttributeError`, and it throws away the reason. That's why you only ever see `PaymentError('failed')`.
4. **It never checks the HTTP status.** A 402 decline or a 500 error page goes to `r.json()['charge_id']`, which fails, and the failure gets retried.
5. **It retries with no delay.** Five back-to-back attempts hit a struggling provider hard and give it no time to recover.

## The fix

- **Every attempt sends the same idempotency key, so retrying is safe.** The provider then makes the charge at most once.
- **Every call has a connect timeout, a read timeout and an overall time limit**, so `pay()` can't hang.
- **Only temporary failures are retried:** timeouts, connection errors, 408/429/5xx. There's a limit on attempts, a random delay between them, and `Retry-After` is respected.
- **Declines and other 4xx responses fail at once** with `PaymentDeclined`.
- **"We don't know if it charged" gets its own error.** It's `PaymentOutcomeUnknown`, separate from "it definitely failed" (`PaymentError`). Don't mark the invoice unpaid or charge it again on `PaymentOutcomeUnknown`. Check with the provider first, by looking up the charge by idempotency key or by webhook.
- **Bugs are no longer caught.** Logs record the invoice id, attempt and status, never the card token.

```python
import logging
import random
import time

import requests

log = logging.getLogger(__name__)

CONNECT_TIMEOUT_S = 3.05   # time to open the TCP/TLS connection
READ_TIMEOUT_S = 10        # time to wait for the provider's response
TOTAL_BUDGET_S = 30        # hard ceiling for the whole pay() call
MAX_ATTEMPTS = 4
BASE_BACKOFF_S = 0.5
MAX_BACKOFF_S = 5
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}


class PaymentError(Exception):
    """Charge definitely did not succeed."""


class PaymentDeclined(PaymentError):
    """Provider rejected the charge (card declined, invalid request). Do not retry."""


class PaymentOutcomeUnknown(PaymentError):
    """We could not confirm whether the charge happened. Reconcile before re-charging."""


def _backoff(attempt, retry_after=None):
    if retry_after is not None:
        try:
            return min(float(retry_after), MAX_BACKOFF_S)
        except ValueError:
            pass
    # full jitter: spreads retries out so many clients don't hit the provider in sync
    return random.uniform(0, min(MAX_BACKOFF_S, BASE_BACKOFF_S * 2 ** attempt))


def pay(invoice, http=requests, sleep=time.sleep, clock=time.monotonic):
    # Same key on every attempt => the provider performs the charge at most once.
    # It must identify this one logical charge; if an invoice can be charged again
    # after a decline, derive it from a persisted payment-attempt id instead.
    idempotency_key = f"invoice-{invoice.id}-charge"
    deadline = clock() + TOTAL_BUDGET_S
    may_have_charged = False  # True once a request may have reached the provider

    for attempt in range(MAX_ATTEMPTS):
        remaining = deadline - clock()
        if remaining <= 0:
            break
        try:
            r = http.post(
                PROVIDER_URL + "/charges",
                json={"amount": invoice.amount, "card": invoice.card_token},
                headers={"Idempotency-Key": idempotency_key},
                timeout=(CONNECT_TIMEOUT_S, min(READ_TIMEOUT_S, remaining)),
            )
        except requests.exceptions.ConnectTimeout:
            # Never connected: the request was not sent.
            log.warning("payment connect timeout", extra={"invoice_id": invoice.id, "attempt": attempt})
            retry_after = None
        except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError):
            # Request may have been received and processed; only the idempotency key makes a retry safe.
            may_have_charged = True
            log.warning("payment transport error", extra={"invoice_id": invoice.id, "attempt": attempt})
            retry_after = None
        else:
            if r.status_code in RETRYABLE_STATUS:
                if r.status_code >= 500:
                    may_have_charged = True
                log.warning("payment provider retryable status",
                            extra={"invoice_id": invoice.id, "attempt": attempt, "status": r.status_code})
                retry_after = r.headers.get("Retry-After")
            elif 400 <= r.status_code < 500:
                # Declined or invalid request: retrying will not change the answer.
                log.info("payment rejected", extra={"invoice_id": invoice.id, "status": r.status_code})
                raise PaymentDeclined(f"provider rejected charge (HTTP {r.status_code})")
            else:
                try:
                    charge_id = r.json()["charge_id"]
                except (ValueError, KeyError, TypeError):
                    # 2xx but unreadable body: the charge probably exists. Do not report it as failed.
                    log.error("payment response unparseable", extra={"invoice_id": invoice.id, "status": r.status_code})
                    raise PaymentOutcomeUnknown("provider returned an unreadable success response")
                log.info("payment succeeded", extra={"invoice_id": invoice.id, "charge_id": charge_id})
                return charge_id

        if attempt < MAX_ATTEMPTS - 1:
            delay = _backoff(attempt, retry_after)
            if clock() + delay >= deadline:
                break
            sleep(delay)

    if may_have_charged:
        raise PaymentOutcomeUnknown("could not confirm charge outcome; reconcile with provider")
    raise PaymentError("payment provider unavailable")
```

The `http`, `sleep` and `clock` parameters let the tests inject fakes. Production callers just call `pay(invoice)`.

## Check these before you ship (I can't see your code or provider docs)

- **Idempotency support is the one thing this fix depends on.** Check that your payment provider supports idempotency keys and what the header is called (`Idempotency-Key` is common, but not universal). **If it doesn't support them, the transport-error/5xx retry branch must not exist.** Retry only `ConnectTimeout`, where the request was never sent, and treat everything else as `PaymentOutcomeUnknown`.
- **The key has to be stable for one logical charge.** `invoice.id` works if an invoice is charged once. If an invoice can be charged again, for example with a new card after a decline, generate the key once per payment attempt and store it. Many providers return the cached first result for a reused key.
- **Callers need to handle three outcomes:** success, `PaymentDeclined`/`PaymentError` (safe to show failure or retry later), and `PaymentOutcomeUnknown` (mark the payment "pending", then reconcile).
- **Don't call `pay()` inside an open database transaction**, because it holds locks for up to 30 s. If the user doesn't need the result in the same request, a queued job fits better. Lower `TOTAL_BUDGET_S` if this runs inside a request with a shorter timeout.
- **Map the error classes to your project's own error types and log fields.** Also set `PROVIDER_URL` from your existing config.

## Summary

```
Change: pay() now has timeouts, an overall time limit, limited retries with random delays,
        an idempotency key reused on every attempt, status-aware error handling, and no catch-all.
Invariants & how enforced: one invoice is charged at most once → provider idempotency key reused
        on every retry; ambiguous outcomes raise PaymentOutcomeUnknown and are not reported as failures.
Failure handling: payment provider → 3.05 s connect / ≤10 s read timeout, 30 s overall limit,
        ≤4 attempts on timeouts/connection errors/408/429/5xx, Retry-After respected (capped 5 s),
        4xx → PaymentDeclined with no retry, retries used up → PaymentError or PaymentOutcomeUnknown.
Tests: test_payment.py (11 tests). They cover success, a timeout on every call, the same key across
        retries, a decline not retried, the attempt limit, never-connected vs. ambiguous failures,
        an unreadable 2xx, Retry-After, the overall time limit, bugs not being caught, and the card
        token never being logged.
        Verification: `python3 -m unittest -v test_payment` → Ran 11 tests, OK.
Not verified / follow-ups: `requests` isn't installed here, so the tests use a small stand-in
        with the same exception classes, plus a fake HTTP client. Nothing has run against the real
        library or your provider. Still to check: the provider's idempotency support and header
        name, how stable the key needs to be, caller handling of PaymentOutcomeUnknown,
        and where pay() runs (transaction or request path).
```

Files: `payment.py` and `test_payment.py`, in the workspace directory.
