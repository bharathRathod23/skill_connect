"""
SkillConnect FastAPI application factory.

Usage (tests)
-------------
    from skillconnect.app import create_app
    from skillconnect.onboarding.sms import FakeSMSGateway
    from skillconnect.onboarding.otp_store import InMemoryOTPStore
    from skillconnect.onboarding.user_repo import InMemoryUserRepo

    app = create_app(
        sms_gateway=FakeSMSGateway(),
        otp_store=InMemoryOTPStore(),
        user_repo=InMemoryUserRepo(),
    )

Usage (production)
------------------
    app = create_app()          # uses RealSMSGateway + InMemoryOTPStore defaults
    uvicorn skillconnect.app:app --host 0.0.0.0 --port 8000
"""
from fastapi import FastAPI

from skillconnect.onboarding.auth_router import build_otp_router
from skillconnect.onboarding.otp_store import InMemoryOTPStore, OTPStore
from skillconnect.onboarding.sms import RealSMSGateway, SMSGateway
from skillconnect.onboarding.user_repo import InMemoryUserRepo, UserRepo
from skillconnect.onboarding.users_router import build_users_router


def create_app(
    sms_gateway: SMSGateway | None = None,
    otp_store: OTPStore | None = None,
    user_repo: UserRepo | None = None,
) -> FastAPI:
    """Create and return a configured FastAPI application instance."""
    app = FastAPI(title="SkillConnect API", version="0.1.0")

    _sms = sms_gateway if sms_gateway is not None else RealSMSGateway()
    _otp = otp_store if otp_store is not None else InMemoryOTPStore()
    _users = user_repo if user_repo is not None else InMemoryUserRepo()

    app.include_router(build_otp_router(_sms, _otp, _users))
    app.include_router(build_users_router(_users))

    return app


# Module-level app instance for `uvicorn skillconnect.app:app`
app = create_app()
