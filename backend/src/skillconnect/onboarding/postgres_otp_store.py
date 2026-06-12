"""
Postgres-backed OTPStore (V12) — the production OTP path.

- Codes are cryptographically random 6-digit numbers (sandbox mode keeps the
  fixed sandbox code so local login stays predictable).
- Only the SHA-256 hash is stored; a DB leak does not leak live codes.
- Codes expire after 10 minutes and are one-time use.
- Verification is capped at MAX_VERIFY_ATTEMPTS wrong tries per code
  (brute-force protection: 5 tries against 1,000,000 combinations).
- The request rate limit (5 / 10 min / number) lives in the DB, so it
  survives restarts and is shared across instances.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.onboarding.otp_store import (
    OTP_TTL_SECONDS,
    RATE_LIMIT_MAX,
    RATE_LIMIT_WINDOW,
    OTPStore,
)
from skillconnect.onboarding.sms import SANDBOX_OTP

MAX_VERIFY_ATTEMPTS = 5


def _hash(otp: str) -> str:
    return hashlib.sha256(otp.encode()).hexdigest()


class PostgresOTPStore(OTPStore):
    def __init__(self, engine: Engine, sandbox: bool = False) -> None:
        self._engine = engine
        self._sandbox = sandbox

    def is_rate_limited(self, phone: str) -> bool:
        with self._engine.begin() as conn:
            count = conn.execute(
                text(
                    "SELECT COUNT(*) FROM otp_requests WHERE phone = :phone "
                    "AND requested_at > NOW() - make_interval(secs => :window)"
                ),
                {"phone": phone, "window": RATE_LIMIT_WINDOW},
            ).scalar_one()
        return count >= RATE_LIMIT_MAX

    def generate_and_store(self, phone: str) -> str:
        otp = SANDBOX_OTP if self._sandbox else f"{secrets.randbelow(1_000_000):06d}"
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO otp_codes (phone, code_hash, expires_at, attempts) "
                    "VALUES (:phone, :hash, NOW() + make_interval(secs => :ttl), 0) "
                    "ON CONFLICT (phone) DO UPDATE SET code_hash = :hash, "
                    "expires_at = NOW() + make_interval(secs => :ttl), attempts = 0"
                ),
                {"phone": phone, "hash": _hash(otp), "ttl": OTP_TTL_SECONDS},
            )
            conn.execute(
                text("INSERT INTO otp_requests (phone) VALUES (:phone)"),
                {"phone": phone},
            )
            # opportunistic cleanup of entries past the rate-limit window
            conn.execute(
                text(
                    "DELETE FROM otp_requests WHERE requested_at < "
                    "NOW() - make_interval(secs => :window)"
                ),
                {"window": RATE_LIMIT_WINDOW},
            )
        return otp

    def verify(self, phone: str, otp: str) -> bool:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "SELECT code_hash, attempts, expires_at < NOW() AS expired "
                    "FROM otp_codes WHERE phone = :phone FOR UPDATE"
                ),
                {"phone": phone},
            ).one_or_none()
            if row is None:
                return False
            if row.expired or row.attempts >= MAX_VERIFY_ATTEMPTS:
                conn.execute(
                    text("DELETE FROM otp_codes WHERE phone = :phone"), {"phone": phone}
                )
                return False
            if hmac.compare_digest(row.code_hash, _hash(otp)):
                # one-time use
                conn.execute(
                    text("DELETE FROM otp_codes WHERE phone = :phone"), {"phone": phone}
                )
                return True
            conn.execute(
                text("UPDATE otp_codes SET attempts = attempts + 1 WHERE phone = :phone"),
                {"phone": phone},
            )
            return False
