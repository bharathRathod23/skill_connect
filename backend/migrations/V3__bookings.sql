-- V3: Bookings and availability schema

-- Enums
CREATE TYPE booking_status AS ENUM (
    'pending_approval',
    'confirmed',
    'completed',
    'cancelled'
);

CREATE TYPE session_location_type AS ENUM (
    'buyer_home',
    'seller_location',
    'online'
);

-- Seller weekly availability slots
CREATE TABLE availability_slots (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    seller_id   UUID NOT NULL,
    weekday     SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),   -- 0=Mon..6=Sun
    start_time  VARCHAR(5) NOT NULL,   -- "HH:MM"
    end_time    VARCHAR(5) NOT NULL    -- "HH:MM"
);

CREATE INDEX idx_availability_slots_seller ON availability_slots (seller_id);

-- Dates a seller has explicitly blocked
CREATE TABLE availability_blocked_dates (
    seller_id    UUID NOT NULL,
    blocked_date DATE NOT NULL,
    PRIMARY KEY (seller_id, blocked_date)
);

-- Bookings
CREATE TABLE bookings (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    listing_id          UUID NOT NULL,
    buyer_id            UUID NOT NULL,
    seller_id           UUID NOT NULL,
    slot_date           DATE NOT NULL,
    slot_time           VARCHAR(5) NOT NULL,         -- "HH:MM"
    duration_minutes    INTEGER NOT NULL CHECK (duration_minutes > 0),
    price_paise         INTEGER NOT NULL CHECK (price_paise > 0),
    session_location    session_location_type NOT NULL,
    status              booking_status NOT NULL DEFAULT 'pending_approval',
    instant             BOOLEAN NOT NULL DEFAULT FALSE,
    notes               TEXT NOT NULL DEFAULT '',
    cancellation_reason TEXT NOT NULL DEFAULT '',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_bookings_buyer  ON bookings (buyer_id);
CREATE INDEX idx_bookings_seller ON bookings (seller_id);
CREATE INDEX idx_bookings_listing ON bookings (listing_id);
