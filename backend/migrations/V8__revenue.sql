CREATE TABLE subscriptions (
    id                    UUID PRIMARY KEY,
    seller_id             UUID NOT NULL UNIQUE,
    tier                  VARCHAR NOT NULL DEFAULT 'free',
    active_listings_count INT NOT NULL DEFAULT 0,
    started_at            TIMESTAMPTZ,
    expires_at            TIMESTAMPTZ
);
