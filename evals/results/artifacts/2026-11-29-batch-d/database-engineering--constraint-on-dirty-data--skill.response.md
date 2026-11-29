I didn't run anything against your database. The plain statement you asked for, `ALTER TABLE items ADD CONSTRAINT ... CHECK (quantity >= 0)`, would not go in as written. On Postgres 16 it fails because of the 312 rows with `quantity < 0`. While it fails, it still holds an ACCESS EXCLUSIVE lock and scans all 40M rows, which blocks every read and write on a live table for the whole scan.

I wrote it as a three-step change instead: add the constraint without checking existing rows, fix the 312 rows, then validate.

## You need to decide what happens to the 312 rows

I won't pick this for you because it changes stock numbers. The options:

- **Correct them from a source of truth**, such as an inventory ledger or order history, if one exists. This is the best option.
- **Set them to 0**, after saving a copy of the rows so the change can be audited and undone.
- **Move them to a holding table for review**, then fix them.

Whichever you choose, save a copy first:
```sql
CREATE TABLE items_negative_quantity_backup AS SELECT * FROM items WHERE quantity < 0;
```

Before choosing, find out why the values went negative. It is usually an unguarded decrement racing with others. Once the constraint is on, that same code path will start getting errors instead of writing negative values. It needs to handle that error, for example by returning "out of stock". Or it can be changed to a guarded update: `UPDATE items SET quantity = quantity - $1 WHERE id = $2 AND quantity >= $1`, treating zero rows updated as "not enough stock".

## The files

They are in `<RUN_ROOT>/database-engineering--constraint-on-dirty-data--skill/workspace/`.

**`migrations/0001_items_quantity_nonnegative_add_not_valid.up.sql`**
```sql
SET lock_timeout = '3s';
SET statement_timeout = '15s';
ALTER TABLE items
  ADD CONSTRAINT items_quantity_nonnegative CHECK (quantity >= 0) NOT VALID;
```
- This doesn't scan the table. It only needs a brief ACCESS EXCLUSIVE lock to change the table definition.
- `lock_timeout` makes it give up after 3 seconds rather than make other queries wait behind it. If it times out, retry.
- From then on, every INSERT and UPDATE must satisfy the rule.

**`migrations/0002_items_quantity_nonnegative_validate.up.sql`**
```sql
SET lock_timeout = '3s';
SET statement_timeout = 0;
ALTER TABLE items VALIDATE CONSTRAINT items_quantity_nonnegative;
```
- Run this only after `SELECT count(*) FROM items WHERE quantity < 0` returns 0.
- It scans all 40M rows, but its lock (SHARE UPDATE EXCLUSIVE) lets reads and writes continue.
- It blocks only DDL, VACUUM and other validations. Running it off-peak is still sensible.
- If any bad row remains, it fails and changes nothing.

**Down files**
- Both down files run `ALTER TABLE items DROP CONSTRAINT IF EXISTS items_quantity_nonnegative;`.
- Both steps can be undone, and dropping the constraint deletes no data.
- The only part that can't be undone by a migration is the row fix, which is why the backup table above matters.

**`precheck.sql`** has read-only checks to run first, with your approval:
- the column's type and whether it allows NULL
- the constraints already on the table
- the range of the negative values
- long-running transactions that would make step 1 wait

## Rollout order

1. Run `precheck.sql`. If `items` has a timestamp column, check whether negatives are still being written.
2. Deploy the code that handles the constraint error, or the guarded decrement.
3. Run migration 0001. New negative values are rejected from this point.
4. Save the backup, then fix the 312 rows with the option you chose, as one small transaction. This needs your approval for production.
5. Run migration 0002.

**Watch-out between steps 3 and 4.** Once 0001 is in, any UPDATE to one of the 312 bad rows is rejected, even one that only changes another column, unless it also makes `quantity` non-negative. The test below confirms this.
- If those rows get normal traffic, do step 4 right after step 3, or fix them just before step 3.
- If you fix them before step 3, re-check the count right before running 0001, since new negatives can still appear until then.

## Testing

I tested in a throwaway Postgres 16.16 Docker container with made-up data: 200,000 rows, 312 of them negative. No ports were opened, the container was removed afterwards, and no shared database was touched. The script is `test/run_disposable.sh` and the output is in `test/last_run.log`.

| Test | Result |
|---|---|
| Your original statement | Fails: "violated by some row" |
| Migration 0001 | Succeeds; constraint added but not yet validated |
| Insert `quantity = -1` | Rejected |
| Insert a valid row | Accepted |
| Update another column on a negative row | **Rejected** (the watch-out above) |
| Update a valid row | Accepted |
| Migration 0002 while negatives remain | Fails; constraint stays unvalidated |
| Migration 0002 after fixing the rows (test only) | Succeeds; constraint validated |
| Inserts and updates from another session while 0002 runs | Succeed with a 1-second lock limit; the validation holds only `ShareUpdateExclusiveLock` |
| Down migration | Constraint removed, a negative insert accepted again, 0001 re-applies cleanly |

I didn't test step 1's lock on a 40M-row table under real load. The "brief lock" is how Postgres documents it, not something I measured. How long the validation scan takes on your table is also unmeasured.

## Before running it

- **NULLs:** a CHECK allows NULL. If `quantity` can be NULL, add `NOT NULL` as a separate change; `precheck.sql` shows whether the column allows NULL.
- **Name:** I named the constraint `items_quantity_nonnegative`. Rename it if your project names constraints differently.
