"""
Postgres-backed ReviewRepo (reviews table, V6).
"""
from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import text as sql_text
from sqlalchemy.engine import Engine

from skillconnect.reviews.models import Review
from skillconnect.reviews.review_repo import ReviewRepo

_COLUMNS = "id, booking_id, listing_id, reviewer_id, reviewee_id, rating, text, is_flagged, created_at"


def _row_to_review(row) -> Review:
    return Review(
        id=row.id,
        booking_id=row.booking_id,
        listing_id=row.listing_id,
        reviewer_id=row.reviewer_id,
        reviewee_id=row.reviewee_id,
        rating=row.rating,
        text=row.text,
        is_flagged=row.is_flagged,
        created_at=row.created_at.isoformat(),
    )


class PostgresReviewRepo(ReviewRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def create(
        self,
        booking_id: str,
        listing_id: str,
        reviewer_id: str,
        reviewee_id: str,
        rating: int,
        text: str,
    ) -> Review:
        if rating not in range(1, 6):
            raise ValueError("rating must be between 1 and 5")
        with self._engine.begin() as conn:
            row = conn.execute(
                sql_text(
                    "INSERT INTO reviews (id, booking_id, listing_id, reviewer_id, "
                    "reviewee_id, rating, text) "
                    "VALUES (:id, :booking_id, :listing_id, :reviewer_id, :reviewee_id, "
                    ":rating, :text) "
                    f"RETURNING {_COLUMNS}"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "booking_id": booking_id,
                    "listing_id": listing_id,
                    "reviewer_id": reviewer_id,
                    "reviewee_id": reviewee_id,
                    "rating": rating,
                    "text": text[:500],
                },
            ).one()
        return _row_to_review(row)

    def get_by_listing(self, listing_id: str) -> list[Review]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                sql_text(
                    f"SELECT {_COLUMNS} FROM reviews WHERE listing_id = :lid ORDER BY created_at"
                ),
                {"lid": listing_id},
            ).all()
        return [_row_to_review(r) for r in rows]

    def get_by_booking(self, booking_id: str) -> list[Review]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                sql_text(
                    f"SELECT {_COLUMNS} FROM reviews WHERE booking_id = :bid ORDER BY created_at"
                ),
                {"bid": booking_id},
            ).all()
        return [_row_to_review(r) for r in rows]

    def flag(self, review_id: str) -> Optional[Review]:
        with self._engine.begin() as conn:
            row = conn.execute(
                sql_text(
                    f"UPDATE reviews SET is_flagged = TRUE WHERE id = :id RETURNING {_COLUMNS}"
                ),
                {"id": review_id},
            ).one_or_none()
        return _row_to_review(row) if row else None

    def get_listing_avg(self, listing_id: str) -> tuple[float, int]:
        """Return (avg_rating, count) for a listing, excluding flagged reviews."""
        with self._engine.begin() as conn:
            row = conn.execute(
                sql_text(
                    "SELECT COALESCE(ROUND(AVG(rating), 2), 0) AS avg, COUNT(*) AS count "
                    "FROM reviews WHERE listing_id = :lid AND is_flagged = FALSE"
                ),
                {"lid": listing_id},
            ).one()
        return (float(row.avg), row.count)
