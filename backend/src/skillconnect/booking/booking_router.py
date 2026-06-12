"""
FastAPI router for bookings and seller availability.

Endpoints
---------
PUT  /api/v1/availability/{seller_id}             — set seller weekly availability slots
GET  /api/v1/availability/{seller_id}             — get seller availability slots
POST /api/v1/bookings                             — create a booking
GET  /api/v1/bookings/user/{user_id}              — list bookings for a user (buyer or seller)
GET  /api/v1/bookings/{booking_id}                — get booking detail
POST /api/v1/bookings/{booking_id}/respond        — seller approves or declines
POST /api/v1/bookings/{booking_id}/cancel         — cancel a booking
"""
from __future__ import annotations

import re
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator

# "HH:MM" with optional ":SS" suffix (browsers' <input type="time"> may emit
# seconds); normalized to "HH:MM" which is what the schema stores.
_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)(:[0-5]\d)?$")


def _normalize_time(v: str) -> str:
    if not _TIME_RE.match(v):
        raise ValueError("time must be HH:MM (24h)")
    return v[:5]

from skillconnect.auth import current_user, require_owner, require_party
from skillconnect.booking.booking_repo import AvailabilityRepo, BookingRepo
from skillconnect.booking.models import BookingStatus, SessionLocation
from skillconnect.listings.listing_repo import ListingRepo
from skillconnect.onboarding.user_repo import UserRepo


def _mask_phone(phone: str | None) -> str | None:
    """+919876543210 -> +91••••••3210 — enough to recognize, not to dial."""
    if not phone or len(phone) < 7:
        return phone
    return f"{phone[:3]}{'•' * (len(phone) - 7)}{phone[-4:]}"


# ── request / response schemas ─────────────────────────────────────────────────

class SlotBody(BaseModel):
    weekday: int       # 0=Mon..6=Sun
    start_time: str    # "HH:MM"
    end_time: str      # "HH:MM"

    @field_validator("weekday")
    @classmethod
    def valid_weekday(cls, v: int) -> int:
        if v not in range(7):
            raise ValueError("weekday must be 0–6")
        return v

    @field_validator("start_time", "end_time")
    @classmethod
    def valid_times(cls, v: str) -> str:
        return _normalize_time(v)


class SetAvailabilityBody(BaseModel):
    slots: list[SlotBody]


class CreateBookingBody(BaseModel):
    listing_id: str
    buyer_id: str
    seller_id: str
    slot_date: str        # "YYYY-MM-DD"
    slot_time: str        # "HH:MM"
    duration_minutes: int
    price_paise: int
    session_location: SessionLocation
    instant: bool = False
    notes: str = ""
    address: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @field_validator("duration_minutes")
    @classmethod
    def positive_duration(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("duration_minutes must be > 0")
        return v

    @field_validator("price_paise")
    @classmethod
    def positive_price(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("price_paise must be > 0")
        return v

    @field_validator("slot_time")
    @classmethod
    def valid_slot_time(cls, v: str) -> str:
        return _normalize_time(v)

    @field_validator("slot_date")
    @classmethod
    def valid_slot_date(cls, v: str) -> str:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
            raise ValueError("slot_date must be YYYY-MM-DD")
        return v


class RespondBody(BaseModel):
    action: Literal["approve", "decline"]


class CancelBody(BaseModel):
    cancelled_by: str
    reason: str = ""


# ── helpers ────────────────────────────────────────────────────────────────────

def _booking_response(booking, listing=None, buyer=None, seller=None) -> dict:
    return {
        "booking_id": booking.id,
        "listing_id": booking.listing_id,
        "listing_title": listing.title if listing else None,
        "listing_category": listing.category if listing else None,
        "buyer_phone": _mask_phone(buyer.mobile_e164) if buyer else None,
        "seller_phone": _mask_phone(seller.mobile_e164) if seller else None,
        "buyer_id": booking.buyer_id,
        "seller_id": booking.seller_id,
        "slot_date": booking.slot_date,
        "slot_time": booking.slot_time,
        "duration_minutes": booking.duration_minutes,
        "price_paise": booking.price_paise,
        "session_location": booking.session_location,
        "status": booking.status,
        "instant": booking.instant,
        "notes": booking.notes,
        "cancellation_reason": booking.cancellation_reason,
        "address": booking.address,
        "latitude": booking.latitude,
        "longitude": booking.longitude,
    }


def _slot_response(slot) -> dict:
    return {
        "slot_id": slot.id,
        "seller_id": slot.seller_id,
        "weekday": slot.weekday,
        "start_time": slot.start_time,
        "end_time": slot.end_time,
        "blocked_dates": slot.blocked_dates,
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_booking_router(
    booking_repo: BookingRepo,
    availability_repo: AvailabilityRepo,
    listing_repo: ListingRepo,
    user_repo: UserRepo,
) -> APIRouter:
    router = APIRouter(tags=["bookings"])

    def _enriched(booking) -> dict:
        """Booking response with the listing (what was booked) and the
        parties' masked phones (who's on each side) attached. Booking
        endpoints are restricted to the booking's parties, so this never
        leaks to strangers."""
        listing = listing_repo.get_by_id(booking.listing_id)
        buyer = user_repo.get_by_id(booking.buyer_id)
        seller = user_repo.get_by_id(booking.seller_id)
        return _booking_response(booking, listing, buyer, seller)

    # ── availability ───────────────────────────────────────────────────────────

    @router.put("/api/v1/availability/{seller_id}")
    def set_availability(
        seller_id: str, body: SetAvailabilityBody, caller: str = Depends(current_user)
    ):
        require_owner(caller, seller_id, "availability calendar")
        slots = availability_repo.set_slots(
            seller_id,
            [s.model_dump() for s in body.slots],
        )
        return {"seller_id": seller_id, "slots": [_slot_response(s) for s in slots]}

    @router.get("/api/v1/availability/{seller_id}")
    def get_availability(seller_id: str):
        slots = availability_repo.get_slots(seller_id)
        return {"seller_id": seller_id, "slots": [_slot_response(s) for s in slots]}

    # ── bookings ───────────────────────────────────────────────────────────────

    @router.post("/api/v1/bookings", status_code=201)
    def create_booking(body: CreateBookingBody, caller: str = Depends(current_user)):
        require_owner(caller, body.buyer_id, "buyer account")

        # Resolve where the session happens so both parties know the address:
        # buyer_home -> buyer must provide it; seller_location -> comes from
        # the listing (which is validated to carry one); online -> none.
        address = body.address.strip()
        latitude, longitude = body.latitude, body.longitude
        if body.session_location == SessionLocation.buyer_home and not address:
            raise HTTPException(
                status_code=422,
                detail="Please provide your address — the seller needs to know "
                       "where the session will happen.",
            )
        if body.session_location == SessionLocation.seller_location:
            listing = listing_repo.get_by_id(body.listing_id)
            address = (listing.address if listing else "") or address
            if listing and listing.latitude is not None:
                latitude, longitude = listing.latitude, listing.longitude
            if not address:
                raise HTTPException(
                    status_code=422,
                    detail="This listing has no address set for sessions at the "
                           "seller's location. The seller must add one first.",
                )
        if body.session_location == SessionLocation.online:
            address = ""
            latitude = longitude = None

        booking = booking_repo.create(
            listing_id=body.listing_id,
            buyer_id=body.buyer_id,
            seller_id=body.seller_id,
            slot_date=body.slot_date,
            slot_time=body.slot_time,
            duration_minutes=body.duration_minutes,
            price_paise=body.price_paise,
            session_location=body.session_location,
            instant=body.instant,
            notes=body.notes,
            address=address,
            latitude=latitude,
            longitude=longitude,
        )
        return _enriched(booking)

    @router.get("/api/v1/bookings/user/{user_id}")
    def list_bookings_for_user(user_id: str, caller: str = Depends(current_user)):
        require_owner(caller, user_id, "booking list")
        bookings = booking_repo.list_by_user(user_id)
        return {"bookings": [_enriched(b) for b in bookings]}

    @router.get("/api/v1/bookings/{booking_id}")
    def get_booking(booking_id: str, caller: str = Depends(current_user)):
        booking = booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Booking not found.")
        require_party(caller, booking.buyer_id, booking.seller_id, what="booking")
        return _enriched(booking)

    @router.post("/api/v1/bookings/{booking_id}/respond")
    def respond_to_booking(
        booking_id: str, body: RespondBody, caller: str = Depends(current_user)
    ):
        booking = booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Booking not found.")
        require_owner(caller, booking.seller_id, "booking request")
        if booking.status != BookingStatus.pending_approval:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot respond to a booking with status '{booking.status}'.",
            )
        new_status = (
            BookingStatus.confirmed if body.action == "approve" else BookingStatus.cancelled
        )
        booking = booking_repo.update_status(booking_id, new_status)
        return _enriched(booking)

    @router.post("/api/v1/bookings/{booking_id}/cancel")
    def cancel_booking(booking_id: str, body: CancelBody, caller: str = Depends(current_user)):
        booking = booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Booking not found.")
        require_party(caller, booking.buyer_id, booking.seller_id, what="booking")
        require_owner(caller, body.cancelled_by, "cancellation")
        if booking.status in (BookingStatus.completed, BookingStatus.cancelled):
            raise HTTPException(
                status_code=400,
                detail=f"Cannot cancel a booking with status '{booking.status}'.",
            )
        booking = booking_repo.cancel(booking_id, body.reason, body.cancelled_by)
        return _enriched(booking)

    return router
