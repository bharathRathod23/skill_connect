-- V7: Trust & Safety — reports, strikes, disputes

CREATE TABLE reports (
    id           TEXT        PRIMARY KEY,
    reporter_id  TEXT        NOT NULL,
    reported_id  TEXT        NOT NULL,
    reason       TEXT        NOT NULL,
    details      TEXT        NOT NULL DEFAULT '',
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_reports_reported_id ON reports (reported_id);

CREATE TABLE strikes (
    id          TEXT        PRIMARY KEY,
    user_id     TEXT        NOT NULL,
    reason      TEXT        NOT NULL,
    note        TEXT        NOT NULL DEFAULT '',
    suspended   BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_strikes_user_id ON strikes (user_id);

CREATE TABLE disputes (
    id               TEXT        PRIMARY KEY,
    booking_id       TEXT        NOT NULL,
    raised_by        TEXT        NOT NULL,
    description      TEXT        NOT NULL DEFAULT '',
    evidence_urls    TEXT[]      NOT NULL DEFAULT '{}',
    status           TEXT        NOT NULL DEFAULT 'open',
    resolution_note  TEXT        NOT NULL DEFAULT '',
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_disputes_booking_id ON disputes (booking_id);
CREATE INDEX idx_disputes_status     ON disputes (status);
