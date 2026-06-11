-- V5: In-app chat messages

CREATE TABLE messages (
    id          TEXT        PRIMARY KEY,
    booking_id  TEXT        NOT NULL,
    sender_id   TEXT        NOT NULL,
    text        TEXT        NOT NULL,
    sent_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    is_system   BOOLEAN     NOT NULL DEFAULT FALSE
);

CREATE INDEX idx_messages_booking_id ON messages (booking_id);
CREATE INDEX idx_messages_sent_at    ON messages (booking_id, sent_at);
