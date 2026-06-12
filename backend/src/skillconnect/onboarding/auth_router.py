"""
FastAPI router for OTP-based authentication.

Endpoints
---------
POST /api/v1/auth/otp/request   — issue OTP (rate-limited: 5 / 10 min / number)
POST /api/v1/auth/otp/verify    — verify OTP, mint session token, create-or-fetch user
"""
import re

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, field_validator

from skillconnect.onboarding.otp_store import OTPStore
from skillconnect.onboarding.sms import SMSDeliveryError, SMSGateway
from skillconnect.onboarding.user_repo import UserRepo

# India mobile E.164: +91 followed by 10 digits starting with 6–9
_INDIA_MOBILE_RE = re.compile(r"^\+91[6-9]\d{9}$")


def _validate_india_mobile(v: str) -> str:
    if not _INDIA_MOBILE_RE.match(v):
        raise ValueError(
            "phone must be a valid Indian mobile number in E.164 format (+91XXXXXXXXXX, "
            "where the subscriber number starts with 6–9)"
        )
    return v


class _OTPRequestBody(BaseModel):
    phone: str

    @field_validator("phone")
    @classmethod
    def phone_valid(cls, v: str) -> str:
        return _validate_india_mobile(v)


class _OTPVerifyBody(BaseModel):
    phone: str
    otp: str
    role: str | None = None

    @field_validator("phone")
    @classmethod
    def phone_valid(cls, v: str) -> str:
        return _validate_india_mobile(v)


def build_otp_router(
    sms_gateway: SMSGateway,
    otp_store: OTPStore,
    user_repo: UserRepo,
) -> APIRouter:
    """
    Build and return the OTP auth router with the given service dependencies
    captured in its closure.  This keeps FastAPI's DI system optional and
    makes test injection trivial.
    """
    router = APIRouter(prefix="/api/v1/auth/otp", tags=["auth"])

    @router.post("/request")
    def request_otp(body: _OTPRequestBody):
        if otp_store.is_rate_limited(body.phone):
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded: maximum 5 OTP requests per 10 minutes per number.",
            )
        otp = otp_store.generate_and_store(body.phone)
        try:
            sms_gateway.send_otp(body.phone, otp)
        except SMSDeliveryError:
            raise HTTPException(
                status_code=502,
                detail="Could not send the OTP right now. Please try again in a moment.",
            )
        except NotImplementedError:
            raise HTTPException(status_code=503, detail="SMS service is not configured.")
        return {"message": "OTP sent"}

    @router.post("/verify")
    def verify_otp(body: _OTPVerifyBody, request: Request):
        if not otp_store.verify(body.phone, body.otp):
            raise HTTPException(status_code=401, detail="Invalid or expired OTP.")

        user = user_repo.get_by_phone(body.phone)
        is_new = user is None
        if is_new:
            user = user_repo.create(body.phone, role=body.role)
        elif body.role is not None:
            # Persist through the repo — direct dataclass mutation only
            # "works" for the in-memory repo and is lost on a DB-backed one.
            user = user_repo.update_role(user.id, body.role)

        token = request.app.state.auth.mint(user.id)
        return JSONResponse(
            status_code=201 if is_new else 200,
            content={
                "user_id": user.id,
                "session_token": token,
                "role": user.role,
                "auth_method": user.auth_method,
            },
        )

    return router
