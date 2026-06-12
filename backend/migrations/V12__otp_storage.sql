-- V12__otp_storage.sql
-- Durable OTP storage for production auth:
--  - otp_codes: one active code per phone, SHA-256 hashed at rest, with
--    expiry and a verify-attempt counter (brute-force cap).
--  - otp_requests: request log powering the sliding-window rate limit
--    (5 requests / 10 minutes / number) across restarts and instances.

CREATE TABLE otp_codes (
    phone       VARCHAR(20) PRIMARY KEY,
    code_hash   TEXT        NOT NULL,
    expires_at  TIMESTAMPTZ NOT NULL,
    attempts    INT         NOT NULL DEFAULT 0
);

CREATE TABLE otp_requests (
    id           BIGSERIAL   PRIMARY KEY,
    phone        VARCHAR(20) NOT NULL,
    requested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_otp_requests_phone_time ON otp_requests (phone, requested_at);
