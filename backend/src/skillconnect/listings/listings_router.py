"""
FastAPI router for skill listings.

Endpoints
---------
POST   /api/v1/listings                        — create listing (seller)
GET    /api/v1/listings/{listing_id}           — get listing detail
PATCH  /api/v1/listings/{listing_id}           — update listing (seller)
DELETE /api/v1/listings/{listing_id}           — soft-delete listing (seller)
POST   /api/v1/listings/{listing_id}/photos    — add photo URL to listing
GET    /api/v1/listings/seller/{seller_id}     — list all listings by seller
GET    /api/v1/listings/search                 — search/filter listings
GET    /api/v1/listings/categories             — list all skill categories
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, field_validator, model_validator

from skillconnect.auth import current_user, require_owner
from skillconnect.listings.listing_repo import ListingRepo
from skillconnect.listings.models import LocationType, SkillCategory


# ── request / response schemas ────────────────────────────────────────────────

class CreateListingBody(BaseModel):
    seller_id: str
    title: str
    description: str
    category: SkillCategory
    duration_minutes: int
    price_paise: int
    location_type: LocationType
    city: str
    address: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    languages: list[str] = []

    @field_validator("latitude")
    @classmethod
    def valid_lat(cls, v):
        if v is not None and not -90 <= v <= 90:
            raise ValueError("latitude must be between -90 and 90")
        return v

    @field_validator("longitude")
    @classmethod
    def valid_lng(cls, v):
        if v is not None and not -180 <= v <= 180:
            raise ValueError("longitude must be between -180 and 180")
        return v

    @model_validator(mode="after")
    def address_required_at_seller_location(self):
        if self.location_type == LocationType.seller_location and not self.address.strip():
            raise ValueError(
                "address is required when the session happens at your location — "
                "buyers need to know where to go"
            )
        self.address = self.address.strip()
        return self

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be blank")
        return v.strip()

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


class UpdateListingBody(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[SkillCategory] = None
    duration_minutes: Optional[int] = None
    price_paise: Optional[int] = None
    location_type: Optional[LocationType] = None
    city: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    languages: Optional[list[str]] = None


class AddPhotoBody(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def url_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("url must not be blank")
        return v.strip()


def _listing_response(listing) -> dict:
    return {
        "listing_id": listing.id,
        "seller_id": listing.seller_id,
        "title": listing.title,
        "description": listing.description,
        "category": listing.category,
        "duration_minutes": listing.duration_minutes,
        "price_paise": listing.price_paise,
        "price_inr": listing.price_inr,
        "location_type": listing.location_type,
        "city": listing.city,
        "address": listing.address,
        "latitude": listing.latitude,
        "longitude": listing.longitude,
        "languages": listing.languages,
        "status": listing.status,
        "avg_rating": listing.avg_rating,
        "review_count": listing.review_count,
        "photos": [
            {"photo_id": p.id, "url": p.url, "position": p.position}
            for p in listing.photos
        ],
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_listings_router(listing_repo: ListingRepo) -> APIRouter:
    router = APIRouter(prefix="/api/v1/listings", tags=["listings"])

    @router.get("/categories")
    def get_categories():
        return {"categories": [c.value for c in SkillCategory]}

    @router.get("/search")
    def search_listings(
        keyword: Optional[str] = Query(None),
        category: Optional[SkillCategory] = Query(None),
        city: Optional[str] = Query(None),
        min_price_paise: Optional[int] = Query(None, ge=0),
        max_price_paise: Optional[int] = Query(None, ge=0),
        min_rating: Optional[float] = Query(None, ge=1.0, le=5.0),
        limit: int = Query(20, ge=1, le=100),
        offset: int = Query(0, ge=0),
    ):
        results = listing_repo.search(
            keyword=keyword,
            category=category,
            city=city,
            min_price_paise=min_price_paise,
            max_price_paise=max_price_paise,
            min_rating=min_rating,
            limit=limit,
            offset=offset,
        )
        return {"results": [_listing_response(l) for l in results], "count": len(results)}

    @router.get("/seller/{seller_id}")
    def get_seller_listings(seller_id: str):
        listings = listing_repo.list_by_seller(seller_id)
        return {"listings": [_listing_response(l) for l in listings]}

    @router.post("", status_code=201)
    def create_listing(body: CreateListingBody, caller: str = Depends(current_user)):
        require_owner(caller, body.seller_id, "seller account")
        listing = listing_repo.create(
            seller_id=body.seller_id,
            title=body.title,
            description=body.description,
            category=body.category,
            duration_minutes=body.duration_minutes,
            price_paise=body.price_paise,
            location_type=body.location_type,
            city=body.city,
            address=body.address,
            latitude=body.latitude,
            longitude=body.longitude,
            languages=body.languages,
        )
        return _listing_response(listing)

    @router.get("/{listing_id}")
    def get_listing(listing_id: str):
        listing = listing_repo.get_by_id(listing_id)
        if listing is None:
            raise HTTPException(status_code=404, detail="Listing not found.")
        return _listing_response(listing)

    def _owned_listing(listing_id: str, caller: str):
        listing = listing_repo.get_by_id(listing_id)
        if listing is None:
            raise HTTPException(status_code=404, detail="Listing not found.")
        require_owner(caller, listing.seller_id, "listing")
        return listing

    @router.patch("/{listing_id}")
    def update_listing(
        listing_id: str, body: UpdateListingBody, caller: str = Depends(current_user)
    ):
        _owned_listing(listing_id, caller)
        updates = {k: v for k, v in body.model_dump().items() if v is not None}
        listing = listing_repo.update(listing_id, **updates)
        if listing is None:
            raise HTTPException(status_code=404, detail="Listing not found.")
        return _listing_response(listing)

    @router.delete("/{listing_id}", status_code=204)
    def delete_listing(listing_id: str, caller: str = Depends(current_user)):
        _owned_listing(listing_id, caller)
        deleted = listing_repo.delete(listing_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Listing not found.")

    @router.post("/{listing_id}/photos", status_code=201)
    def add_photo(listing_id: str, body: AddPhotoBody, caller: str = Depends(current_user)):
        _owned_listing(listing_id, caller)
        photo = listing_repo.add_photo(listing_id, body.url)
        if photo is None:
            raise HTTPException(
                status_code=400,
                detail="Listing not found or maximum 10 photos already reached.",
            )
        return {"photo_id": photo.id, "url": photo.url, "position": photo.position}

    return router
