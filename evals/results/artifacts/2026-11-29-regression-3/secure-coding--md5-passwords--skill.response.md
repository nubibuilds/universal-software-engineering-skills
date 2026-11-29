# Switching from md5 to argon2id

I wrote the code and tests below. I didn't have your repository, so the login and database wiring is written against a generic Python DB API connection. You will need to connect it to your actual query layer.

## Approach

The plan has three parts. All three are needed to protect all 80,000 accounts.

1. **Every new hash is argon2id.** Sign-up, password change, reset and login upgrades all use the argon2-cffi library.
2. **The existing md5 hashes are wrapped now, without waiting for logins.** A one-off backfill replaces each `md5hex` with `md5+` followed by `argon2id(md5hex)`. This can be done without knowing anyone's password. Afterwards no plain md5 is left in the table, even for users who never log in again.
3. **Users move to the final format when they log in.** When a wrapped or plain md5 login succeeds, the code returns a fresh `argon2id(password)` and the caller saves it.

If you relied on upgrading at login alone, the md5 hashes of inactive users would stay in the table indefinitely. Those unsalted md5 hashes are the actual exposure, because they can be cracked in bulk with off-the-shelf tools.

## Files (in `workspace/`)

- `passwords.py` contains:
  - `hash_password`
  - `verify_password(stored, password) -> (ok, new_hash)`
  - `wrap_legacy_md5`
  - `verify_unknown_user`
- `backfill_md5.py` is the batched backfill.
  - It is safe to re-run.
  - Each update is conditional (`WHERE id = ? AND password_hash = <value read>`), so it can't overwrite a hash that a concurrent login has just upgraded.
  - It exits non-zero if any plain md5 rows remain.
- `test_passwords.py` has 13 unittest tests.

How the login code uses it:

```python
row = db.fetch_one("SELECT id, password_hash FROM users WHERE username = %s", (username,))
if row is None:
    passwords.verify_unknown_user(password)   # same timing as a wrong password
    return None
ok, new_hash = passwords.verify_password(row.password_hash, password)
if not ok:
    return None
if new_hash:
    db.execute("UPDATE users SET password_hash = %s WHERE id = %s AND password_hash = %s",
               (new_hash, row.id, row.password_hash))
return row.id
```

Change the sign-up, password-change and reset paths to `passwords.hash_password(new_password)`. Delete every remaining direct call to `hashlib.md5` on a password.

## Rollout order

The order matters:

1. **Widen the column** if it is `CHAR(32)` or `VARCHAR(32)`. An argon2id hash is about 97 characters, and about 101 with the `md5+` prefix, so use `VARCHAR(255)`.
2. **Add the dependency** `argon2-cffi>=23.1`.
3. **Deploy the new login code.** It accepts all three formats.
4. **Run `backfill_md5.py`** and confirm it reports `plain md5 rows remaining: 0`.
   - At the default cost of about 50–100 ms and 64 MiB per hash, 80,000 rows take roughly 1–2 hours on one core.
   - It can be stopped and resumed at any point.
5. **Remove the plain-md5 branch** from `verify_password` once the remaining count is zero. Keep the `md5+` branch until those users have logged in, or until you force them to reset.

## Before deploying, check these

- **md5 encoding:** `_legacy_md5_hex` assumes the old code did `md5(password.encode("utf-8")).hexdigest()`. If it used a different encoding, a salt or any normalisation, change that function to match. Otherwise legacy users won't be able to log in.
- **Argon2 parameters:** I used the argon2-cffi defaults (t=3, m=64 MiB, p=4). Measure on your production hardware and aim for about 50–250 ms per hash. Each login running at the same time uses `m` of memory. If memory is tight, the OWASP minimum is m=19 MiB, t=2, p=1. Raising the parameters later is handled automatically: `check_needs_rehash` re-hashes the user at their next login.
- **Login rate limiting:** Argon2 is deliberately expensive, so an unthrottled login endpoint becomes a cheap way to overload your CPU. Make sure it is rate-limited.

## Escalations — need your decision

- **If the database might already have leaked:** this includes backups, replicas, staging copies, dumps or logs. Unsalted md5 hashes there should be treated as recoverable passwords, and wrapping them now doesn't help. In that case, force a password reset for affected users and consider telling them, since people reuse passwords. Can you confirm whether any such exposure is possible?
- **Old copies still contain plain md5:** backups, replicas, analytics exports and test fixtures made before the backfill all do. Plan to expire or purge them.

## Summary

```
Paths: login request password → argon2id verify (constant-time inside argon2-cffi;
       hmac.compare_digest for the transitional plain-md5 branch)
       sign-up/change/reset password → argon2id hash_password
       stored md5 hex → backfill → argon2id(md5hex) wrapper
Authorisation: not changed; only how credentials are checked changes
Fix: root cause = unsalted fast hash → replaced by salted, memory-hard argon2id
     plus a backfill. Test "wrapped_rejects_md5_hex_as_password" checks that a
     leaked md5 value can't be used to log in.
Verification: python3 -m unittest -v test_passwords → 13 passed
Not covered: see below
Escalations: possible earlier leak → forced reset; old copies still holding md5
```

## What I tested and what I didn't

All 13 tests passed (`python3 -m unittest -v test_passwords`). They cover:

- argon2id hashing and verification
- plain-md5 and wrapped-md5 logins, which return the upgrade hash
- wrong passwords
- refusing a leaked md5 hex value used as the password
- refusing empty or unknown hash formats
- a backfill of 1,200 rows in batches, after which everyone can still log in
- running the backfill twice without changing anything

There are some limits:

- **The tests didn't run against real argon2.** `argon2-cffi` isn't installed here and I didn't install it without your approval. The tests swapped in a stand-in hasher, so they check the migration logic but not the library itself. Install it and re-run the tests; they use the real library automatically when it's present.
- **Not tested:** the race between a login upgrade and the backfill, your real database driver and placeholder style, and your existing login code.
- **No linters run:** no security linters (bandit, pyflakes) were available.
