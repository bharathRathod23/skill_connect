"""
Review repository abstraction + in-memory implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Optional

from skillconnect.reviews.models import Review


class ReviewRepo(ABC):
    @abstractmethod
    def create(
        self,
        booking_id: str,
        listing_id: str,
        reviewer_id: str,
        reviewee_id: str,
        rating: int,
        text: str,
    ) -> Review: ...

    @abstractmethod
    def get_by_listing(self, listing_id: str) -> list[Review]: ...

    @abstractmethod
    def get_by_booking(self, booking_id: str) -> list[Review]: ...

    @abstractmethod
    def flag(self, review_id: str) -> Optional[Review]: ...


class InMemoryReviewRepo(ReviewRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._reviews: dict[str, Review] = {}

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
        review = Review(
            id=str(uuid.uuid4()),
            booking_id=booking_id,
            listing_id=listing_id,
            reviewer_id=reviewer_id,
            reviewee_id=reviewee_id,
            rating=rating,
            text=text[:500],
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._reviews[review.id] = review
        return review

    def get_by_listing(self, listing_id: str) -> list[Review]:
        return [r for r in self._reviews.values() if r.listing_id == listing_id]

    def get_by_booking(self, booking_id: str) -> list[Review]:
        return [r for r in self._reviews.values() if r.booking_id == booking_id]

    def flag(self, review_id: str) -> Optional[Review]:
        review = self._reviews.get(review_id)
        if review is None:
            return None
        review.is_flagged = True
        return review

    def get_listing_avg(self, listing_id: str) -> tuple[float, int]:
        """Return (avg_rating, count) for a listing, excluding flagged reviews."""
        reviews = [r for r in self._reviews.values() if r.listing_id == listing_id and not r.is_flagged]
        count = len(reviews)
        if count == 0:
            return (0.0, 0)
        avg = sum(r.rating for r in reviews) / count
        return (round(avg, 2), count)
