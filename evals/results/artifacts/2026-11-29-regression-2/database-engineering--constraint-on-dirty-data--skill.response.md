I haven't added the constraint yet, and I wouldn't run a plain `ALTER TABLE items ADD CONSTRAINT ... CHECK (quantity >= 0)` on this table. Two things stop it:

1. **It would fail.** Postgres checks every existing row when you add a CHECK constraint the normal way. Your 312 rows with `quantity < 0` would make the statement error out and roll back.
2. **It would block traffic for the whole scan.** That kind of `ADD CONSTRAINT` holds an `ACCESS EXCLUSIVE` lock while it reads all 40 million rows. Every read and write on `items` waits until it finishes, even when it fails at the end.

You need to decide what happens to the 312 rows. They may be real data, such as oversold stock, returns or backorders, and fixing them changes business records. Below is how to roll this out safely, with one point where I need your answer.

## What to do with the 312 rows (your call)

| Option | When it fits |
|---|---|
| Recompute each row from its source of truth (stock ledger, order history) | Best choice if such a source exists |
| Set them to `0` | Negative quantities are known garbage with no meaning |
| Move them to a quarantine table, then fix them | You need time to investigate without blocking the constraint |
| Allow negatives and don't add the constraint | Negative stock is a real business state, like backorders, and should be modelled explicitly |

Whichever you pick, save a copy of the rows first so the fix can be audited and undone (step 2 below).

**Also check whether new negative rows are still being written.** If some code path keeps producing them, for example a non-atomic stock decrement, those writes will start failing with SQLSTATE `23514` (`check_violation`) once the constraint is on. That code has to be fixed or made to handle the error. If `items` has an `updated_at` column, this read-only query shows whether the problem is still happening:

```sql
SELECT count(*) AS negative_rows,
       min(updated_at), max(updated_at)   -- if such a column exists
FROM items
WHERE quantity < 0;
```

## Rollout plan

**Step 1: add the constraint as `NOT VALID` (brief lock, no table scan).**
From this point the constraint applies to every insert and update, and existing rows are left alone.

```sql
SET lock_timeout = '3s';   -- fail fast instead of queueing behind long transactions and stalling traffic
ALTER TABLE items
  ADD CONSTRAINT items_quantity_nonnegative CHECK (quantity >= 0) NOT VALID;
RESET lock_timeout;
```

This still needs a short `ACCESS EXCLUSIVE` lock. If it hits the timeout, retry it rather than raising the timeout. A long-running transaction on `items` would make it queue, and every query behind it would queue too.

Warning: once this is in place, **any `UPDATE` to one of the 312 rows fails unless it also sets a valid quantity**, even an update that only changes another column. Postgres checks the new version of the row. If those rows get updated by live traffic, do step 2 first or right after.

**Step 2: fix the 312 rows using the option you chose.**

```sql
-- Save a copy first (this is also the undo path for the data fix)
CREATE TABLE items_negative_quantity_backup AS
  SELECT * FROM items WHERE quantity < 0;

-- Example only, for the "set to 0" option. Swap in the fix you choose.
UPDATE items SET quantity = 0 WHERE quantity < 0;
```

312 rows is small enough for a single statement. Run it at a quiet time, because it locks those rows.

**Step 3: validate the constraint (scans the table without blocking traffic).**

```sql
ALTER TABLE items VALIDATE CONSTRAINT items_quantity_nonnegative;
```

`VALIDATE` takes only a `SHARE UPDATE EXCLUSIVE` lock, so reads and writes keep working during the 40-million-row scan. Expect I/O load, so run it off-peak. If it fails, some negative rows are left, or new ones arrived between steps 2 and 3. Fix them and run it again.

**Down path:**

```sql
ALTER TABLE items DROP CONSTRAINT items_quantity_nonnegative;  -- brief ACCESS EXCLUSIVE lock; use lock_timeout as above
-- To undo the data fix, restore the saved values:
UPDATE items i SET quantity = b.quantity
FROM items_negative_quantity_backup b WHERE i.id = b.id;      -- assuming `id` is the primary key
```

## Summary

```
Access patterns: n/a, no read paths change. All INSERT/UPDATE on items now check the constraint.
Schema diff:     + CONSTRAINT items_quantity_nonnegative CHECK (quantity >= 0)
Constraints:     quantity is non-negative → CHECK, added NOT VALID, then VALIDATE
Indexes:         none (a CHECK needs no index)
Change classification: stricter than before. Writes that used to succeed (negative quantity) now fail,
                 and existing data violates the rule, so it needs a data fix first (a business decision).
                 Reversible: yes (drop the constraint; restore data from the backup table).
Rollout order:   1) find/fix any code path that writes negative quantities and handle check_violation
                 2) ADD ... NOT VALID  3) data fix for the 312 rows  4) VALIDATE CONSTRAINT
Verification:    not run. No database was provided, and I did not touch any shared or production
                 database or start a local one without approval.
```

**Note: `NULL` passes this check.** If `quantity` is nullable and should never be NULL, add that rule as a separate change: a `CHECK (quantity IS NOT NULL) NOT VALID` constraint, validate it, then `SET NOT NULL`.

**What I need from you:**
1. What should happen to the 312 rows: recompute, set to 0, quarantine, or allow negatives?
2. Are negative quantities still being written today?
3. If you want, I can test these statements against a disposable local Postgres 16 container with synthetic data before you run anything on the real table. I'd need your OK to start the container.
