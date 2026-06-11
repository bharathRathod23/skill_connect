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

from skillconnect.listings.listing_repo import InMemoryListingRepo, ListingRepo
from skillconnect.listings.listings_router import build_listings_router
from skillconnect.onboarding.auth_router import build_otp_router
from skillconnect.onboarding.otp_store import InMemoryOTPStore, OTPStore
from skillconnect.onboarding.sms import FakeSMSGateway, RealSMSGateway, SMSGateway
from skillconnect.onboarding.user_repo import InMemoryUserRepo, UserRepo
from skillconnect.onboarding.users_router import build_users_router

from skillconnect.booking.booking_repo import (
    AvailabilityRepo,
    BookingRepo,
    InMemoryAvailabilityRepo,
    InMemoryBookingRepo,
)
from skillconnect.booking.booking_router import build_booking_router
from skillconnect.payments.payment_repo import InMemoryPaymentRepo, PaymentRepo
from skillconnect.payments.payment_gateway import PaymentGateway, StubPaymentGateway
from skillconnect.payments.payments_router import build_payments_router
from skillconnect.chat.chat_repo import ChatRepo, InMemoryChatRepo
from skillconnect.chat.chat_router import build_chat_router
from skillconnect.reviews.review_repo import InMemoryReviewRepo, ReviewRepo
from skillconnect.reviews.reviews_router import build_reviews_router
from skillconnect.trust.trust_repo import InMemoryTrustRepo, TrustRepo
from skillconnect.trust.trust_router import build_trust_router
from skillconnect.revenue.revenue_repo import InMemoryRevenueRepo, RevenueRepo
from skillconnect.revenue.revenue_router import build_revenue_router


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
) -> FastAPI:
    """Create and return a configured FastAPI application instance."""
    app = FastAPI(title="SkillConnect API", version="0.3.0")

    if sms_gateway is None:
        sms_gateway = (
            FakeSMSGateway()
            if os.getenv("SKILLCONNECT_SMS_BACKEND") == "fake"
            else RealSMSGateway()
        )
    _sms = sms_gateway
    _otp = otp_store if otp_store is not None else InMemoryOTPStore()
    _users = user_repo if user_repo is not None else InMemoryUserRepo()
    _listings = listing_repo if listing_repo is not None else InMemoryListingRepo()
    _bookings = booking_repo if booking_repo is not None else InMemoryBookingRepo()
    _availability = availability_repo if availability_repo is not None else InMemoryAvailabilityRepo()
    _payments = payment_repo if payment_repo is not None else InMemoryPaymentRepo()
    _gateway = payment_gateway if payment_gateway is not None else StubPaymentGateway()
    _chat = chat_repo if chat_repo is not None else InMemoryChatRepo()
    _reviews = review_repo if review_repo is not None else InMemoryReviewRepo()
    _trust = trust_repo if trust_repo is not None else InMemoryTrustRepo()
    _revenue = revenue_repo if revenue_repo is not None else InMemoryRevenueRepo()

    app.include_router(build_otp_router(_sms, _otp, _users))
    app.include_router(build_users_router(_users))
    app.include_router(build_listings_router(_listings))
    app.include_router(build_booking_router(_bookings, _availability))
    app.include_router(build_payments_router(_payments, _gateway))
    app.include_router(build_chat_router(_chat))
    app.include_router(build_reviews_router(_reviews, _listings))
    app.include_router(build_trust_router(_trust))
    app.include_router(build_revenue_router(_revenue))

    return app


# Module-level app instance for `uvicorn skillconnect.app:app`
app = create_app()
