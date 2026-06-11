"""
FastAPI router for reviews.

Endpoints
---------
POST /api/v1/reviews                             — submit a review
GET  /api/v1/reviews/listing/{listing_id}        — reviews for a listing
GET  /api/v1/reviews/booking/{booking_id}        — reviews for a booking
POST /api/v1/reviews/{review_id}/flag            — flag a review
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator

from skillconnect.auth import current_user, require_owner
from skillconnect.reviews.review_repo import InMemoryReviewRepo, ReviewRepo
from skillconnect.listings.listing_repo import ListingRepo


# ── request / response schemas ─────────────────────────────────────────────────

class CreateReviewBody(BaseModel):
    booking_id: str
    listing_id: str
    reviewer_id: str
    reviewee_id: str
    rating: int
    text: str = ""

    @field_validator("rating")
    @classmethod
    def valid_rating(cls, v: int) -> int:
        if v not in range(1, 6):
            raise ValueError("rating must be between 1 and 5")
        return v

    @field_validator("text")
    @classmethod
    def truncate_text(cls, v: str) -> str:
        return v[:500]


# ── helpers ────────────────────────────────────────────────────────────────────

def _review_response(review) -> dict:
    return {
        "review_id": review.id,
        "booking_id": review.booking_id,
        "listing_id": review.listing_id,
        "reviewer_id": review.reviewer_id,
        "reviewee_id": review.reviewee_id,
        "rating": review.rating,
        "text": review.text,
        "is_flagged": review.is_flagged,
        "created_at": review.created_at,
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_reviews_router(review_repo: ReviewRepo, listing_repo: ListingRepo) -> APIRouter:
    router = APIRouter(tags=["reviews"])

    @router.post("/api/v1/reviews", status_code=201)
    def create_review(body: CreateReviewBody, caller: str = Depends(current_user)):
        require_owner(caller, body.reviewer_id, "review")
        try:
            review = review_repo.create(
                booking_id=body.booking_id,
                listing_id=body.listing_id,
                reviewer_id=body.reviewer_id,
                reviewee_id=body.reviewee_id,
                rating=body.rating,
                text=body.text,
            )
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc))

        # Update listing avg rating
        if isinstance(review_repo, InMemoryReviewRepo):
            avg, count = review_repo.get_listing_avg(body.listing_id)
        else:
            # For non-in-memory repos that may expose get_listing_avg
            avg, count = getattr(review_repo, "get_listing_avg", lambda lid: (0.0, 0))(body.listing_id)

        listing_repo.update_rating(body.listing_id, avg, count)
        return _review_response(review)

    @router.get("/api/v1/reviews/listing/{listing_id}")
    def get_reviews_by_listing(listing_id: str):
        reviews = review_repo.get_by_listing(listing_id)
        return {"listing_id": listing_id, "reviews": [_review_response(r) for r in reviews]}

    @router.get("/api/v1/reviews/booking/{booking_id}")
    def get_reviews_by_booking(booking_id: str):
        reviews = review_repo.get_by_booking(booking_id)
        return {"booking_id": booking_id, "reviews": [_review_response(r) for r in reviews]}

    @router.post("/api/v1/reviews/{review_id}/flag")
    def flag_review(review_id: str, caller: str = Depends(current_user)):
        review = review_repo.flag(review_id)
        if review is None:
            raise HTTPException(status_code=404, detail="Review not found.")
        return _review_response(review)

    return router
