I added `renew_loan(store, loan_id, today)`. It pushes the due date back by the normal loan period (14 days). It refuses to renew a loan that has been returned, is overdue, or has already been renewed twice. The full test suite passes, including 8 new tests for renewal.

**How it behaves**
- The new due date is the current due date plus 14 days, not `today` plus 14. Renewing a loan due 15 March gives 29 March, and a second renewal gives 12 April.
- A loan counts as overdue only once `today` is past the due date, so it can still be renewed on the day it is due.
- If a renewal is refused, it raises `LoanError` (the same error borrowing and returning use) and leaves both the due date and the renewal count unchanged. An unknown loan ID raises the same `LoanError` that `store.get` already raises.
- When a loan fails more than one rule, the error names the first one checked: returned, then overdue, then the renewal limit.

**What changed**
- `library/loans.py`: added a `MAX_RENEWALS = 2` constant, a `renewals: int = 0` field on `Loan`, and the `renew_loan()` function. The date math uses the existing `dates.add_days`, `dates.days_overdue` and `dates.LOAN_PERIOD_DAYS`, as the README asks.
- `tests/test_loans.py`: added a `RenewLoanTests` class. It covers a normal renewal, renewing on the due date, a second renewal, a refused third renewal, refusals for overdue and returned loans, a refused renewal not using up one of the two allowed, and an unknown loan ID.

**Testing**
- Before the change: `python3 -m unittest discover -s tests` ran 6 tests, all passing.
- With only the new tests added: 14 tests, 8 errors, all because `renew_loan` didn't exist yet.
- After the change: 14 tests, all passing.
- No existing test was changed or removed. The project has no linter or type checker set up, so none was run.

**Decisions for you**
- I read "extends the due date" as starting from the current due date. If you meant 14 days from `today`, it's a one-line change.
- I made the renewal limit a constant in `loans.py`. You might prefer it next to `LOAN_PERIOD_DAYS` in `library/dates.py`.
- Renewal doesn't check for waiting reservations. Libraries often block renewal when someone else has reserved the book, but it wasn't asked for, so I left it out.
