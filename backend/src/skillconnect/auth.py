"""
Session authentication and endpoint authorization.

- ``AuthService`` mints and verifies signed JWTs (HS256, python-jose) with
  expiry. The secret comes from ``SKILLCONNECT_JWT_SECRET``; when unset, an
  ephemeral per-process secret is generated (fine for sandbox — sessions die
  with the process; set the env var in production).
- ``current_user`` is a FastAPI dependency: it reads the ``Authorization:
  Bearer <token>`` header, verifies it against the app's AuthService, and
  returns the caller's user_id. 401 on missing/invalid/expired tokens.
- ``require_owner`` enforces resource ownership. 403 on mismatch.
- ``require_admin`` gates internal endpoints behind ``X-Admin-Key`` matching
  ``SKILLCONNECT_ADMIN_API_KEY`` (503 if the key is not configured).
"""
from __future__ import annotations

import logging
import secrets as _secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request
from jose import JWTError, jwt

_ALGORITHM = "HS256"

logger = logging.getLogger("skillconnect.auth")


class AuthService:
    def __init__(self, secret: str | None = None, ttl_minutes: int = 1440) -> None:
        self._secret = secret or _secrets.token_hex(32)
        self._ttl = timedelta(minutes=ttl_minutes)

    def mint(self, user_id: str) -> str:
        now = datetime.now(timezone.utc)
        return jwt.encode(
            {"sub": user_id, "iat": now, "exp": now + self._ttl},
            self._secret,
            algorithm=_ALGORITHM,
        )

    def verify(self, token: str) -> str:
        """Return the user_id for a valid token; raise HTTP 401 otherwise."""
        try:
            payload = jwt.decode(token, self._secret, algorithms=[_ALGORITHM])
        except JWTError as exc:
            logger.info("auth_reject reason=jwt_invalid detail=%s", type(exc).__name__)
            raise HTTPException(status_code=401, detail="Invalid or expired session token.")
        user_id = payload.get("sub")
        if not user_id:
            logger.info("auth_reject reason=no_sub_claim")
            raise HTTPException(status_code=401, detail="Invalid or expired session token.")
        return user_id


def current_user(request: Request) -> str:
    """FastAPI dependency: the authenticated caller's user_id."""
    auth_service: AuthService | None = getattr(request.app.state, "auth", None)
    if auth_service is None:  # app factory always sets this; defensive only
        raise HTTPException(status_code=500, detail="Auth service not configured.")
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() == "bearer" and token:
        return auth_service.verify(token)

    # Fallback: some environments (corporate proxies / browser extensions
    # that intercept and rebuild requests) strip the Authorization header
    # while passing custom headers through. The client sends the same JWT
    # in X-Session-Token as well; verification is identical.
    alt_token = request.headers.get("X-Session-Token", "")
    if alt_token:
        return auth_service.verify(alt_token)

    logger.info(
        "auth_reject reason=missing_header path=%s header_present=%s "
        "header_names=%s referer=%s ua=%s",
        request.url.path, bool(header),
        ",".join(request.headers.keys()),
        request.headers.get("referer", "-"),
        request.headers.get("user-agent", "-")[:60],
    )
    raise HTTPException(
        status_code=401,
        detail="Missing bearer token. Authenticate via /api/v1/auth/otp/verify.",
    )


def require_owner(caller_id: str, owner_id: str, what: str = "resource") -> None:
    """403 unless the authenticated caller owns the resource."""
    if caller_id != owner_id:
        raise HTTPException(status_code=403, detail=f"You do not own this {what}.")


def require_party(caller_id: str, *party_ids: str, what: str = "resource") -> None:
    """403 unless the caller is one of the parties to the resource."""
    if caller_id not in party_ids:
        raise HTTPException(status_code=403, detail=f"You are not a party to this {what}.")


def require_admin(request: Request) -> None:
    """FastAPI dependency: gate internal/admin endpoints behind X-Admin-Key."""
    configured: str | None = getattr(request.app.state, "admin_api_key", None)
    if not configured:
        raise HTTPException(status_code=503, detail="Admin API key is not configured.")
    supplied = request.headers.get("X-Admin-Key", "")
    if not _secrets.compare_digest(supplied, configured):
        raise HTTPException(status_code=403, detail="Invalid admin key.")
