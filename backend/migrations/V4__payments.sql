-- V4: Payments and GST invoices

CREATE TABLE payments (
    id                       TEXT        PRIMARY KEY,
    booking_id               TEXT        NOT NULL,
    buyer_id                 TEXT        NOT NULL,
    seller_id                TEXT        NOT NULL,
    amount_paise             INTEGER     NOT NULL CHECK (amount_paise > 0),
    method                   TEXT        NOT NULL,   -- upi | card | net_banking
    status                   TEXT        NOT NULL DEFAULT 'initiated',
    gateway_ref              TEXT        NOT NULL DEFAULT '',
    platform_commission_paise INTEGER    NOT NULL DEFAULT 0,
    seller_payout_paise      INTEGER     NOT NULL DEFAULT 0,
    refund_status            TEXT        NOT NULL DEFAULT 'none',
    gst_invoice_number       TEXT        NOT NULL DEFAULT '',
    created_at               TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at               TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_payments_booking_id ON payments (booking_id);
CREATE INDEX idx_payments_buyer_id   ON payments (buyer_id);
CREATE INDEX idx_payments_seller_id  ON payments (seller_id);

CREATE TABLE gst_invoices (
    invoice_number  TEXT        PRIMARY KEY,
    payment_id      TEXT        NOT NULL REFERENCES payments (id),
    booking_id      TEXT        NOT NULL,
    buyer_id        TEXT        NOT NULL,
    amount_paise    INTEGER     NOT NULL,
    gst_paise       INTEGER     NOT NULL,
    total_paise     INTEGER     NOT NULL,
    issued_at       TEXT        NOT NULL
);

CREATE INDEX idx_gst_invoices_payment_id ON gst_invoices (payment_id);
