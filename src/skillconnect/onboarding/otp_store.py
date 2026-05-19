"""
OTP storage and rate-limiting.

OTPStore — abstract interface.
InMemoryOTPStore — in-memory implementation for sandbox / tests.

Rate limit: 5 requests per 10-minute sliding window per phone number.
OTP TTL: 10 minutes.
Sandbox OTP: always "654321" (satisfies AC-002 fixed sandbox OTP requirement).
"""
import time
from abc import ABC, abstractmethod

from skillconnect.onboarding.sms import SANDBOX_OTP

OTP_TTL_SECONDS: int = 600       # 10 minutes
RATE_LIMIT_MAX: int = 5          # requests allowed per window
RATE_LIMIT_WINDOW: int = 600     # 10-minute sliding window


class OTPStore(ABC):
    @abstractmethod
    def is_rate_limited(self, phone: str) -> bool:
        """Return True if the phone has hit the request rate limit."""

    @abstractmethod
    def generate_and_store(self, phone: str) -> str:
        """
        Generate an OTP for *phone*, persist it with an expiry timestamp,
        record this request for rate-limiting, and return the OTP string.

        Callers MUST check is_rate_limited() before calling this method.
        """

    @abstractmethod
    def verify(self, phone: str, otp: str) -> bool:
        """
        Verify *otp* for *phone*.  Returns True iff the OTP matches and has
        not expired.  A successful verify consumes the OTP (one-time use).
        """


class InMemoryOTPStore(OTPStore):
    """Thread-unsafe in-memory store suitable for single-process tests."""

    def __init__(self) -> None:
        # phone -> (otp_code, expiry_monotonic)
        self._store: dict[str, tuple[str, float]] = {}
        # phone -> list of request timestamps (monotonic)
        self._requests: dict[str, list[float]] = {}

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------

    def _recent_request_count(self, phone: str) -> int:
        now = time.monotonic()
        bucket = [t for t in self._requests.get(phone, []) if now - t < RATE_LIMIT_WINDOW]
        self._requests[phone] = bucket
        return len(bucket)

    # ------------------------------------------------------------------
    # OTPStore interface
    # ------------------------------------------------------------------

    def is_rate_limited(self, phone: str) -> bool:
        return self._recent_request_count(phone) >= RATE_LIMIT_MAX

    def generate_and_store(self, phone: str) -> str:
        otp = SANDBOX_OTP
        expiry = time.monotonic() + OTP_TTL_SECONDS
        self._store[phone] = (otp, expiry)

        now = time.monotonic()
        bucket = self._requests.get(phone, [])
        bucket.append(now)
        self._requests[phone] = bucket

        return otp

    def verify(self, phone: str, otp: str) -> bool:
        entry = self._store.get(phone)
        if entry is None:
            return False
        stored_otp, expiry = entry
        if time.monotonic() > expiry:
            del self._store[phone]
            return False
        if stored_otp == otp:
            del self._store[phone]
            return True
        return False
