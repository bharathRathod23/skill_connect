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

Usage (local sandbox — OTP is always "654321")
-----------------------------------------------
    SKILLCONNECT_SMS_BACKEND=fake uvicorn skillconnect.app:app --reload
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text as _sql_text

from skillconnect.auth import AuthService
from skillconnect.db import create_db_engine, get_settings
from skillconnect.observability import RequestLoggingMiddleware, configure_logging
from skillconnect.listings.listing_repo import InMemoryListingRepo, ListingRepo
from skillconnect.listings.listings_router import build_listings_router
from skillconnect.onboarding.auth_router import build_otp_router
from skillconnect.onboarding.otp_store import InMemoryOTPStore, OTPStore
from skillconnect.onboarding.postgres_otp_store import PostgresOTPStore
from skillconnect.onboarding.sms import (
    FakeSMSGateway,
    MSG91SMSGateway,
    RealSMSGateway,
    SMSGateway,
    TwilioSMSGateway,
)
from skillconnect.onboarding.postgres_repo import PostgresUserRepo
from skillconnect.onboarding.user_repo import InMemoryUserRepo, UserRepo
from skillconnect.onboarding.users_router import build_users_router

from skillconnect.booking.booking_repo import (
    AvailabilityRepo,
    BookingRepo,
    InMemoryAvailabilityRepo,
    InMemoryBookingRepo,
)
from skillconnect.booking.booking_router import build_booking_router
from skillconnect.booking.postgres_repo import (
    PostgresAvailabilityRepo,
    PostgresBookingRepo,
)
from skillconnect.chat.postgres_repo import PostgresChatRepo
from skillconnect.listings.postgres_repo import PostgresListingRepo
from skillconnect.payments.postgres_repo import PostgresPaymentRepo
from skillconnect.reviews.postgres_repo import PostgresReviewRepo
from skillconnect.revenue.postgres_repo import PostgresRevenueRepo
from skillconnect.trust.postgres_repo import PostgresTrustRepo
from skillconnect.payments.payment_repo import InMemoryPaymentRepo, PaymentRepo
from skillconnect.payments.payment_gateway import (
    PaymentGateway,
    RazorpayGateway,
    StubPaymentGateway,
)
from skillconnect.payments.payments_router import build_payments_router
from skillconnect.chat.chat_repo import ChatRepo, InMemoryChatRepo
from skillconnect.chat.chat_router import build_chat_router
from skillconnect.reviews.review_repo import InMemoryReviewRepo, ReviewRepo
from skillconnect.reviews.reviews_router import build_reviews_router
from skillconnect.trust.trust_repo import InMemoryTrustRepo, TrustRepo
from skillconnect.trust.trust_router import build_trust_router
from skillconnect.revenue.revenue_repo import InMemoryRevenueRepo, RevenueRepo
from skillconnect.revenue.revenue_router import build_revenue_router


def _default_sms_gateway() -> SMSGateway:
    """Select the SMS provider from SKILLCONNECT_SMS_BACKEND
    (fake | msg91 | twilio). Fails fast on missing credentials."""
    backend = os.getenv("SKILLCONNECT_SMS_BACKEND", "")
    if backend == "fake":
        return FakeSMSGateway()
    if backend == "msg91":
        auth_key = os.getenv("MSG91_AUTH_KEY", "")
        template_id = os.getenv("MSG91_TEMPLATE_ID", "")
        if not auth_key or not template_id:
            raise RuntimeError(
                "SKILLCONNECT_SMS_BACKEND=msg91 requires MSG91_AUTH_KEY and MSG91_TEMPLATE_ID."
            )
        return MSG91SMSGateway(auth_key=auth_key, template_id=template_id)
    if backend == "twilio":
        sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        token = os.getenv("TWILIO_AUTH_TOKEN", "")
        from_number = os.getenv("TWILIO_FROM_NUMBER", "")
        if not sid or not token or not from_number:
            raise RuntimeError(
                "SKILLCONNECT_SMS_BACKEND=twilio requires TWILIO_ACCOUNT_SID, "
                "TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER."
            )
        return TwilioSMSGateway(account_sid=sid, auth_token=token, from_number=from_number)
    return RealSMSGateway()  # unconfigured: fails loudly on first use


def _default_payment_gateway() -> PaymentGateway:
    """Select the payment gateway from SKILLCONNECT_PAYMENT_BACKEND.

    - ``razorpay``: real Razorpay adapter; requires RAZORPAY_KEY_ID and
      RAZORPAY_KEY_SECRET (fails fast if missing).
    - anything else (default): always-succeeding stub for sandbox/tests.
    """
    if os.getenv("SKILLCONNECT_PAYMENT_BACKEND") == "razorpay":
        key_id = os.getenv("RAZORPAY_KEY_ID", "")
        key_secret = os.getenv("RAZORPAY_KEY_SECRET", "")
        if not key_id or not key_secret:
            raise RuntimeError(
                "SKILLCONNECT_PAYMENT_BACKEND=razorpay requires "
                "RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET to be set."
            )
        return RazorpayGateway(key_id=key_id, key_secret=key_secret)
    return StubPaymentGateway()


def create_app(
    sms_gateway: SMSGateway | None = None,
    otp_store: OTPStore | None = None,
    user_repo: UserRepo | None = None,
    listing_repo: ListingRepo | None = None,
    booking_repo: BookingRepo | None = None,
    availability_repo: AvailabilityRepo | None = None,
    payment_repo: PaymentRepo | None = None,
    payment_gateway: PaymentGateway | None = None,
    chat_repo: ChatRepo | None = None,
    review_repo: ReviewRepo | None = None,
    trust_repo: TrustRepo | None = None,
    revenue_repo: RevenueRepo | None = None,
    payment_webhook_secret: str | None = None,
    jwt_secret: str | None = None,
    admin_api_key: str | None = None,
) -> FastAPI:
    """Create and return a configured FastAPI application instance."""
    configure_logging()
    app = FastAPI(title="SkillConnect API", version="0.4.0")
    app.add_middleware(RequestLoggingMiddleware)

    if sms_gateway is None:
        sms_gateway = _default_sms_gateway()
    _sms = sms_gateway

    # Storage backend: Postgres when SKILLCONNECT_DATABASE_URL is set
    # (local Docker, Supabase, RDS — any Postgres), in-memory otherwise.
    _settings = get_settings()
    _engine = create_db_engine(_settings.database_url) if _settings.database_url else None

    # Session auth: signed JWTs. Without SKILLCONNECT_JWT_SECRET the secret is
    # ephemeral (sessions die with the process) — set it in production.
    app.state.auth = AuthService(
        secret=jwt_secret if jwt_secret is not None else _settings.jwt_secret,
        ttl_minutes=_settings.jwt_ttl_minutes,
    )
    app.state.admin_api_key = (
        admin_api_key if admin_api_key is not None else _settings.admin_api_key
    )

    # CORS: explicit allowlist (Vite dev server by default; comma-separated
    # SKILLCONNECT_CORS_ORIGINS in production).
    _origins = [
        o.strip()
        for o in os.getenv("SKILLCONNECT_CORS_ORIGINS", "http://localhost:5173").split(",")
        if o.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=[
            "Authorization", "Content-Type", "X-Admin-Key",
            "X-Client-Version", "X-Client-Diag", "X-Session-Token",
        ],
    )

    def _pick(injected, postgres_cls, inmemory_cls):
        """Explicit injection wins; else Postgres when configured; else in-memory."""
        if injected is not None:
            return injected
        if _engine is not None:
            return postgres_cls(_engine)
        return inmemory_cls()

    if otp_store is not None:
        _otp = otp_store
    elif _engine is not None:
        # Durable codes + rate limits (multi-instance safe). Sandbox mode
        # (fake SMS) keeps the fixed sandbox code for predictable local login.
        _otp = PostgresOTPStore(_engine, sandbox=isinstance(_sms, FakeSMSGateway))
    else:
        _otp = InMemoryOTPStore()
    _users = _pick(user_repo, PostgresUserRepo, InMemoryUserRepo)
    _listings = _pick(listing_repo, PostgresListingRepo, InMemoryListingRepo)
    _bookings = _pick(booking_repo, PostgresBookingRepo, InMemoryBookingRepo)
    _availability = _pick(availability_repo, PostgresAvailabilityRepo, InMemoryAvailabilityRepo)
    _payments = _pick(payment_repo, PostgresPaymentRepo, InMemoryPaymentRepo)
    _gateway = payment_gateway if payment_gateway is not None else _default_payment_gateway()
    _webhook_secret = (
        payment_webhook_secret
        if payment_webhook_secret is not None
        else os.getenv("RAZORPAY_WEBHOOK_SECRET")
    )
    _chat = _pick(chat_repo, PostgresChatRepo, InMemoryChatRepo)
    _reviews = _pick(review_repo, PostgresReviewRepo, InMemoryReviewRepo)
    _trust = _pick(trust_repo, PostgresTrustRepo, InMemoryTrustRepo)
    _revenue = _pick(revenue_repo, PostgresRevenueRepo, InMemoryRevenueRepo)

    @app.get("/health", tags=["ops"])
    def health():
        """Liveness + dependency check (used by Docker/orchestrator probes)."""
        if _engine is not None:
            try:
                with _engine.connect() as conn:
                    conn.execute(_sql_text("SELECT 1"))
            except Exception:  # noqa: BLE001 — any DB failure means degraded
                return JSONResponse(
                    status_code=503,
                    content={"status": "degraded", "database": "unreachable"},
                )
            return {"status": "ok", "database": "ok"}
        return {"status": "ok", "database": "not_configured"}

    app.include_router(build_otp_router(_sms, _otp, _users))
    app.include_router(build_users_router(_users))
    app.include_router(build_listings_router(_listings))
    app.include_router(build_booking_router(_bookings, _availability, _listings, _users))
    app.include_router(build_payments_router(_payments, _gateway, _webhook_secret))
    app.include_router(build_chat_router(_chat, _bookings))
    app.include_router(build_reviews_router(_reviews, _listings))
    app.include_router(build_trust_router(_trust))
    app.include_router(build_revenue_router(_revenue))

    return app


# Module-level app instance for `uvicorn skillconnect.app:app`
app = create_app()
