"""
Booking and availability repository abstractions + in-memory implementations.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import Optional

from skillconnect.booking.models import (
    AvailabilitySlot,
    Booking,
    BookingStatus,
    SessionLocation,
)


# ── Booking repository ─────────────────────────────────────────────────────────

class BookingRepo(ABC):
    @abstractmethod
    def create(
        self,
        listing_id: str,
        buyer_id: str,
        seller_id: str,
        slot_date: str,
        slot_time: str,
        duration_minutes: int,
        price_paise: int,
        session_location: SessionLocation,
        instant: bool,
        notes: str,
        address: str = "",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> Booking: ...

    @abstractmethod
    def get_by_id(self, booking_id: str) -> Optional[Booking]: ...

    @abstractmethod
    def list_by_user(self, user_id: str) -> list[Booking]: ...

    @abstractmethod
    def update_status(self, booking_id: str, status: BookingStatus) -> Optional[Booking]: ...

    @abstractmethod
    def cancel(self, booking_id: str, reason: str, cancelled_by: str) -> Optional[Booking]: ...


class InMemoryBookingRepo(BookingRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._bookings: dict[str, Booking] = {}

    def create(
        self,
        listing_id: str,
        buyer_id: str,
        seller_id: str,
        slot_date: str,
        slot_time: str,
        duration_minutes: int,
        price_paise: int,
        session_location: SessionLocation,
        instant: bool,
        notes: str,
        address: str = "",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> Booking:
        status = BookingStatus.confirmed if instant else BookingStatus.pending_approval
        booking = Booking(
            id=str(uuid.uuid4()),
            listing_id=listing_id,
            buyer_id=buyer_id,
            seller_id=seller_id,
            slot_date=slot_date,
            slot_time=slot_time,
            duration_minutes=duration_minutes,
            price_paise=price_paise,
            session_location=session_location,
            status=status,
            instant=instant,
            notes=notes,
            address=address,
            latitude=latitude,
            longitude=longitude,
        )
        self._bookings[booking.id] = booking
        return booking

    def get_by_id(self, booking_id: str) -> Optional[Booking]:
        return self._bookings.get(booking_id)

    def list_by_user(self, user_id: str) -> list[Booking]:
        return [
            b for b in self._bookings.values()
            if b.buyer_id == user_id or b.seller_id == user_id
        ]

    def update_status(self, booking_id: str, status: BookingStatus) -> Optional[Booking]:
        booking = self._bookings.get(booking_id)
        if booking is None:
            return None
        booking.status = status
        return booking

    def cancel(self, booking_id: str, reason: str, cancelled_by: str) -> Optional[Booking]:
        booking = self._bookings.get(booking_id)
        if booking is None:
            return None
        booking.status = BookingStatus.cancelled
        booking.cancellation_reason = reason
        return booking


# ── Availability repository ────────────────────────────────────────────────────

class AvailabilityRepo(ABC):
    @abstractmethod
    def set_slots(self, seller_id: str, slots: list[dict]) -> list[AvailabilitySlot]: ...

    @abstractmethod
    def get_slots(self, seller_id: str) -> list[AvailabilitySlot]: ...

    @abstractmethod
    def block_date(self, seller_id: str, date: str) -> None: ...

    @abstractmethod
    def is_slot_available(self, seller_id: str, slot_date: str, slot_time: str) -> bool: ...


class InMemoryAvailabilityRepo(AvailabilityRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        # seller_id -> list[AvailabilitySlot]
        self._slots: dict[str, list[AvailabilitySlot]] = {}
        # seller_id -> set of blocked ISO date strings
        self._blocked: dict[str, set[str]] = {}

    def set_slots(self, seller_id: str, slots: list[dict]) -> list[AvailabilitySlot]:
        availability_slots = [
            AvailabilitySlot(
                id=str(uuid.uuid4()),
                seller_id=seller_id,
                weekday=s["weekday"],
                start_time=s["start_time"],
                end_time=s["end_time"],
            )
            for s in slots
        ]
        self._slots[seller_id] = availability_slots
        return availability_slots

    def get_slots(self, seller_id: str) -> list[AvailabilitySlot]:
        slots = self._slots.get(seller_id, [])
        blocked = self._blocked.get(seller_id, set())
        for slot in slots:
            slot.blocked_dates = list(blocked)
        return slots

    def block_date(self, seller_id: str, date: str) -> None:
        if seller_id not in self._blocked:
            self._blocked[seller_id] = set()
        self._blocked[seller_id].add(date)

    def is_slot_available(self, seller_id: str, slot_date: str, slot_time: str) -> bool:
        blocked = self._blocked.get(seller_id, set())
        if slot_date in blocked:
            return False

        # derive weekday from ISO date (0=Mon..6=Sun)
        from datetime import date as date_cls
        try:
            d = date_cls.fromisoformat(slot_date)
        except ValueError:
            return False
        weekday = d.weekday()

        slots = self._slots.get(seller_id, [])
        for slot in slots:
            if slot.weekday != weekday:
                continue
            if slot.start_time <= slot_time < slot.end_time:
                return True
        return False
