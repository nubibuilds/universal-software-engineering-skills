I switched password hashing to **Argon2id** using `argon2-cffi`, a vetted library. I also wrote a migration that protects all 80,000 existing users right away. Nobody has to reset their password, and you don't need anyone's plaintext.

## The approach

You can't rehash an MD5 digest into Argon2 without the original password. If you only upgrade users when they log in, every inactive user keeps a crackable unsalted MD5 hash forever. So there are two layers:

1. **Wrap now (batch job):** every stored `md5(pw)` becomes `argon2id(md5(pw))`. The MD5 digest is then gone from the table and each row is salted and slow to crack.
2. **Upgrade on login:** when a wrapped or legacy user logs in successfully, their hash is replaced with plain `argon2id(pw)`.

Stored formats after the change:

| Format | Meaning |
|---|---|
| `$argon2id$v=19$...` | New hash, the target state |
| `md5-argon2id$$argon2id$...` | Wrapped legacy hash, upgraded at next login |
| 32 hex characters | Raw MD5. Only exists until the batch job has run |

## Files (in the workspace)

- `passwords.py`
  - `hash_password()`: use it for registration, password change and reset.
  - `verify_password(stored, pw) -> (ok, new_hash)`: handles all three formats.
    - Rejects unknown formats and missing users.
    - Runs a dummy Argon2 check for missing users, so a login attempt can't reveal whether an account exists by how long it takes.
    - Asks for a rehash when Argon2 parameters are raised later.
- `migrate_md5.py`: the batch wrap job.
  - Uses keyset pagination and spreads the hashing across CPU cores.
  - Each `UPDATE` is a compare-and-swap (`WHERE id = ? AND password_hash = <old md5>`), so it never overwrites a user who logs in and gets upgraded while the job runs.
  - Safe to re-run. It exits non-zero if any raw MD5 rows remain.
- `test_passwords.py`: 10 tests.

Login code change (on your side):

```python
row = db.fetch_user(username)                       # parameterised query
ok, new_hash = verify_password(row.password_hash if row else None, password)
if ok and new_hash:
    db.execute("UPDATE users SET password_hash = %s WHERE id = %s AND password_hash = %s",
               (new_hash, row.id, row.password_hash))
if not ok:
    return generic_login_failure()                  # same message for unknown user / bad password
```

## Rollout order

1. **Widen the column first.** Argon2 strings are about 100 characters (wrapped ones about 115). If `password_hash` is `CHAR(32)` or `VARCHAR(32)`, change it to `VARCHAR(255)` or `TEXT`.
2. Deploy the new `passwords.py` and the login change. It accepts all three formats, so the old data keeps working.
3. Run `python migrate_md5.py` (it reads `DATABASE_URL` from the environment). One hash took about 26 ms here. That makes 80k about 35 minutes on one core, or a few minutes with all cores. Measure on your own hardware.
4. When it reports `0 raw md5 rows remain`, delete the "Transitional only" raw-MD5 branch in `verify_password`.

## Check these before deploying

- **Encoding:** `_legacy_md5_hex` assumes the old code did `md5(password.encode("utf-8")).hexdigest()`. If it used another encoding, or trimmed or lowercased the password, copy that exactly. Otherwise users with non-ASCII passwords will be locked out.
- **Other MD5 call sites:** I had no repository, so I couldn't search for them. Look for `md5` in password-change (old-password check), reset, admin "set password" paths, seed or fixture scripts, and any other service reading `users.password_hash`. All of them must go through `hash_password` and `verify_password`.
- **Backups still hold MD5 hashes.** Wrapping fixes the live table, not old dumps or replicas' snapshots. Apply your backup retention policy, or treat old backups as sensitive.

## Escalate

- **If the users table or a backup may ever have leaked:** unsalted MD5 cracks quickly. Wrapping does not protect passwords that have already been cracked. In that case, force password resets and notify users, which is your security and legal owners' decision.

## Report

```
Paths: login request password → verify_password → argon2id verify (constant-time inside the library; hmac.compare_digest on the transitional md5 branch)
       registration/change/reset password → hash_password → users.password_hash (argon2id, random salt)
       users.password_hash (md5) → migrate_md5 → argon2id(md5) wrap, compare-and-swap parameterised UPDATE
Authorisation: no new entry points; the login and change-password flows themselves were not available to review
Fix: root cause = unsalted fast hash at rest → slow salted argon2id plus an immediate wrap of all existing rows.
     Tests: the MD5 digest is no longer present in stored values; submitting a leaked digest as the password is rejected (pass-the-hash).
     Siblings: not searchable without the repository (see "Other MD5 call sites" above)
Verification: python -m pytest -q → 10 passed (argon2-cffi 25.1.0, Python 3.15, SQLite standing in for your DB).
     Not covered: your real DB engine and column type, your actual login code, the legacy encoding assumption, and the psycopg __main__ entry point (not run).
Escalations: possible past exposure of MD5 hashes (live DB or backups) → forced reset decision
```
