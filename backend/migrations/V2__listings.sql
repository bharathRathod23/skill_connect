-- V2__listings.sql
-- Skill listings: categories, listings table, portfolio photos.

CREATE TYPE skill_category AS ENUM (
    'cooking',
    'fitness',
    'beauty_salon',
    'music_dance',
    'academic_tutoring',
    'photography',
    'craft_hobby',
    'other'
);

CREATE TYPE location_type AS ENUM ('buyer_home', 'seller_location', 'online');

CREATE TYPE listing_status AS ENUM ('draft', 'active', 'suspended', 'deleted');

CREATE TABLE listings (
    id              UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    seller_id       UUID            NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title           VARCHAR(120)    NOT NULL,
    description     TEXT            NOT NULL,
    category        skill_category  NOT NULL,
    duration_minutes INT            NOT NULL CHECK (duration_minutes > 0),
    price_paise     BIGINT          NOT NULL CHECK (price_paise > 0),  -- price in paise (1 INR = 100 paise)
    location_type   location_type   NOT NULL,
    city            VARCHAR(100)    NOT NULL,
    languages       TEXT[]          NOT NULL DEFAULT '{}',
    status          listing_status  NOT NULL DEFAULT 'active',
    avg_rating      NUMERIC(3,2)    DEFAULT NULL,
    review_count    INT             NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ     NOT NULL DEFAULT NOW()
);

CREATE INDEX listings_seller_idx ON listings(seller_id);
CREATE INDEX listings_category_idx ON listings(category);
CREATE INDEX listings_city_idx ON listings(city);
CREATE INDEX listings_status_idx ON listings(status);

CREATE TABLE listing_photos (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    listing_id  UUID        NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    url         TEXT        NOT NULL,
    position    SMALLINT    NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX listing_photos_listing_idx ON listing_photos(listing_id);
