-- 2.3.0: align with the accounts service naming
ALTER TABLE orders RENAME COLUMN customer_ref TO customer_id;
