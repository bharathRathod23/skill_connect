-- V6: Ratings and reviews

CREATE TABLE reviews (
    id           TEXT        PRIMARY KEY,
    booking_id   TEXT        NOT NULL,
    listing_id   TEXT        NOT NULL,
    reviewer_id  TEXT        NOT NULL,
    reviewee_id  TEXT        NOT NULL,
    rating       SMALLINT    NOT NULL CHECK (rating BETWEEN 1 AND 5),
    text         TEXT        NOT NULL DEFAULT '',
    is_flagged   BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reviews_listing_id  ON reviews (listing_id);
CREATE INDEX idx_reviews_booking_id  ON reviews (booking_id);
CREATE INDEX idx_reviews_reviewee_id ON reviews (reviewee_id);
