CREATE TABLE payments (
    id           BIGINT PRIMARY KEY,
    amount_cents BIGINT NOT NULL,
    refunded     BOOLEAN NOT NULL DEFAULT FALSE
);
