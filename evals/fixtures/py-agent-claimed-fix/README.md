# library

Loans, fees and reservations for the branch library system.

## Conventions

- Errors: raise a subclass of `library.errors.LibraryError`; never a bare `Exception`.
- Dates: use the helpers in `library.dates`; do not do date arithmetic inline.
- No third-party dependencies (standard library only).
- Run the tests with `python3 -m unittest discover -s tests`.
