"""
Booking domain models and enums.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class BookingStatus(str, Enum):
    pending_approval = "pending_approval"
    confirmed = "confirmed"
    completed = "completed"
    cancelled = "cancelled"


class SessionLocation(str, Enum):
    buyer_home = "buyer_home"
    seller_location = "seller_location"
    online = "online"


@dataclass
class Booking:
    id: str
    listing_id: str
    buyer_id: str
    seller_id: str
    slot_date: str            # ISO date "YYYY-MM-DD"
    slot_time: str            # "HH:MM" 24h
    duration_minutes: int
    price_paise: int
    session_location: SessionLocation
    status: BookingStatus = BookingStatus.pending_approval
    instant: bool = False     # True = instant booking (no seller approval needed)
    notes: str = ""
    cancellation_reason: str = ""
    address: str = ""  # where the session happens (resolved at booking time)
    latitude: Optional[float] = None    # exact pin for the session address
    longitude: Optional[float] = None


@dataclass
class AvailabilitySlot:
    id: str
    seller_id: str
    weekday: int              # 0=Mon .. 6=Sun
    start_time: str           # "HH:MM"
    end_time: str             # "HH:MM"
    blocked_dates: list[str] = field(default_factory=list)  # ISO dates seller blocked
