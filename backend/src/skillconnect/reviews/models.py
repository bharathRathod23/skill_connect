"""
Reviews domain models.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Review:
    id: str
    booking_id: str
    listing_id: str
    reviewer_id: str     # who wrote the review
    reviewee_id: str     # who is being reviewed (seller or buyer)
    rating: int          # 1-5
    text: str            # max 500 chars; "" if not provided
    is_flagged: bool = False
    created_at: str = ""  # ISO datetime
