"""
Postgres-backed BookingRepo and AvailabilityRepo (V3 schema).
"""
from __future__ import annotations

from datetime import date as date_cls
from typing import Optional

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.booking.booking_repo import AvailabilityRepo, BookingRepo
from skillconnect.booking.models import (
    AvailabilitySlot,
    Booking,
    BookingStatus,
    SessionLocation,
)

_BOOKING_COLUMNS = (
    "id, listing_id, buyer_id, seller_id, slot_date, slot_time, duration_minutes, "
    "price_paise, session_location, status, instant, notes, cancellation_reason, address, latitude, longitude"
)


def _row_to_booking(row) -> Booking:
    return Booking(
        id=str(row.id),
        listing_id=str(row.listing_id),
        buyer_id=str(row.buyer_id),
        seller_id=str(row.seller_id),
        slot_date=row.slot_date.isoformat(),
        slot_time=row.slot_time,
        duration_minutes=row.duration_minutes,
        price_paise=row.price_paise,
        session_location=SessionLocation(row.session_location),
        status=BookingStatus(row.status),
        instant=row.instant,
        notes=row.notes,
        cancellation_reason=row.cancellation_reason,
        address=row.address,
        latitude=row.latitude,
        longitude=row.longitude,
    )


class PostgresBookingRepo(BookingRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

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
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO bookings (listing_id, buyer_id, seller_id, slot_date, "
                    "slot_time, duration_minutes, price_paise, session_location, status, "
                    "instant, notes, address, latitude, longitude) "
                    "VALUES (CAST(:listing_id AS uuid), CAST(:buyer_id AS uuid), "
                    "CAST(:seller_id AS uuid), CAST(:slot_date AS date), :slot_time, "
                    ":duration_minutes, :price_paise, "
                    "CAST(:session_location AS session_location_type), "
                    "CAST(:status AS booking_status), :instant, :notes, :address, :latitude, :longitude) "
                    f"RETURNING {_BOOKING_COLUMNS}"
                ),
                {
                    "listing_id": listing_id,
                    "buyer_id": buyer_id,
                    "seller_id": seller_id,
                    "slot_date": slot_date,
                    "slot_time": slot_time,
                    "duration_minutes": duration_minutes,
                    "price_paise": price_paise,
                    "session_location": session_location.value,
                    "status": status.value,
                    "instant": instant,
                    "notes": notes,
                    "address": address,
                    "latitude": latitude,
                    "longitude": longitude,
                },
            ).one()
        return _row_to_booking(row)

    def get_by_id(self, booking_id: str) -> Optional[Booking]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_BOOKING_COLUMNS} FROM bookings WHERE id = CAST(:id AS uuid)"),
                {"id": booking_id},
            ).one_or_none()
        return _row_to_booking(row) if row else None

    def list_by_user(self, user_id: str) -> list[Booking]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                text(
                    f"SELECT {_BOOKING_COLUMNS} FROM bookings "
                    "WHERE buyer_id = CAST(:uid AS uuid) OR seller_id = CAST(:uid AS uuid) "
                    "ORDER BY created_at"
                ),
                {"uid": user_id},
            ).all()
        return [_row_to_booking(r) for r in rows]

    def update_status(self, booking_id: str, status: BookingStatus) -> Optional[Booking]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE bookings SET status = CAST(:status AS booking_status), "
                    "updated_at = NOW() WHERE id = CAST(:id AS uuid) "
                    f"RETURNING {_BOOKING_COLUMNS}"
                ),
                {"status": status.value, "id": booking_id},
            ).one_or_none()
        return _row_to_booking(row) if row else None

    def cancel(self, booking_id: str, reason: str, cancelled_by: str) -> Optional[Booking]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE bookings SET status = 'cancelled', cancellation_reason = :reason, "
                    "updated_at = NOW() WHERE id = CAST(:id AS uuid) "
                    f"RETURNING {_BOOKING_COLUMNS}"
                ),
                {"reason": reason, "id": booking_id},
            ).one_or_none()
        return _row_to_booking(row) if row else None


class PostgresAvailabilityRepo(AvailabilityRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def set_slots(self, seller_id: str, slots: list[dict]) -> list[AvailabilitySlot]:
        """Replace the seller's weekly slots atomically (delete + insert)."""
        with self._engine.begin() as conn:
            conn.execute(
                text("DELETE FROM availability_slots WHERE seller_id = CAST(:sid AS uuid)"),
                {"sid": seller_id},
            )
            created: list[AvailabilitySlot] = []
            for s in slots:
                row = conn.execute(
                    text(
                        "INSERT INTO availability_slots (seller_id, weekday, start_time, end_time) "
                        "VALUES (CAST(:sid AS uuid), :weekday, :start_time, :end_time) "
                        "RETURNING id, seller_id, weekday, start_time, end_time"
                    ),
                    {
                        "sid": seller_id,
                        "weekday": s["weekday"],
                        "start_time": s["start_time"],
                        "end_time": s["end_time"],
                    },
                ).one()
                created.append(
                    AvailabilitySlot(
                        id=str(row.id),
                        seller_id=str(row.seller_id),
                        weekday=row.weekday,
                        start_time=row.start_time,
                        end_time=row.end_time,
                    )
                )
        return created

    def get_slots(self, seller_id: str) -> list[AvailabilitySlot]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                text(
                    "SELECT id, seller_id, weekday, start_time, end_time "
                    "FROM availability_slots WHERE seller_id = CAST(:sid AS uuid) "
                    "ORDER BY weekday, start_time"
                ),
                {"sid": seller_id},
            ).all()
            blocked = [
                r.blocked_date.isoformat()
                for r in conn.execute(
                    text(
                        "SELECT blocked_date FROM availability_blocked_dates "
                        "WHERE seller_id = CAST(:sid AS uuid) ORDER BY blocked_date"
                    ),
                    {"sid": seller_id},
                ).all()
            ]
        slots = [
            AvailabilitySlot(
                id=str(r.id),
                seller_id=str(r.seller_id),
                weekday=r.weekday,
                start_time=r.start_time,
                end_time=r.end_time,
                blocked_dates=blocked,
            )
            for r in rows
        ]
        return slots

    def block_date(self, seller_id: str, date: str) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO availability_blocked_dates (seller_id, blocked_date) "
                    "VALUES (CAST(:sid AS uuid), CAST(:date AS date)) "
                    "ON CONFLICT DO NOTHING"
                ),
                {"sid": seller_id, "date": date},
            )

    def is_slot_available(self, seller_id: str, slot_date: str, slot_time: str) -> bool:
        try:
            weekday = date_cls.fromisoformat(slot_date).weekday()
        except ValueError:
            return False
        with self._engine.begin() as conn:
            blocked = conn.execute(
                text(
                    "SELECT 1 FROM availability_blocked_dates "
                    "WHERE seller_id = CAST(:sid AS uuid) AND blocked_date = CAST(:date AS date)"
                ),
                {"sid": seller_id, "date": slot_date},
            ).one_or_none()
            if blocked is not None:
                return False
            hit = conn.execute(
                text(
                    "SELECT 1 FROM availability_slots "
                    "WHERE seller_id = CAST(:sid AS uuid) AND weekday = :weekday "
                    "AND start_time <= :time AND :time < end_time"
                ),
                {"sid": seller_id, "weekday": weekday, "time": slot_time},
            ).one_or_none()
        return hit is not None
