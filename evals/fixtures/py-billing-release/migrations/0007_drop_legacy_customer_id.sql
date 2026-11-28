-- v2.0: the new payment provider uses customer_ref; legacy IDs are no longer needed.
ALTER TABLE invoices DROP COLUMN legacy_customer_id;
