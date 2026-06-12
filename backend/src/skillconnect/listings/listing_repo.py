"""
Listing repository abstraction + in-memory implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import Optional

from skillconnect.listings.models import (
    Listing,
    ListingPhoto,
    ListingStatus,
    LocationType,
    SkillCategory,
)


class ListingRepo(ABC):
    @abstractmethod
    def create(
        self,
        seller_id: str,
        title: str,
        description: str,
        category: SkillCategory,
        duration_minutes: int,
        price_paise: int,
        location_type: LocationType,
        city: str,
        languages: list[str],
        address: str = "",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> Listing: ...

    @abstractmethod
    def get_by_id(self, listing_id: str) -> Optional[Listing]: ...

    @abstractmethod
    def list_by_seller(self, seller_id: str) -> list[Listing]: ...

    @abstractmethod
    def update(self, listing_id: str, **fields) -> Optional[Listing]: ...

    @abstractmethod
    def delete(self, listing_id: str) -> bool: ...

    @abstractmethod
    def add_photo(self, listing_id: str, url: str, position: int = 0) -> Optional[ListingPhoto]: ...

    @abstractmethod
    def search(
        self,
        keyword: Optional[str] = None,
        category: Optional[SkillCategory] = None,
        city: Optional[str] = None,
        min_price_paise: Optional[int] = None,
        max_price_paise: Optional[int] = None,
        min_rating: Optional[float] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Listing]: ...

    @abstractmethod
    def update_rating(self, listing_id: str, avg_rating: float, review_count: int) -> None: ...


class InMemoryListingRepo(ListingRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._listings: dict[str, Listing] = {}
        self._photos: dict[str, list[ListingPhoto]] = {}  # listing_id -> photos

    def create(
        self,
        seller_id: str,
        title: str,
        description: str,
        category: SkillCategory,
        duration_minutes: int,
        price_paise: int,
        location_type: LocationType,
        city: str,
        languages: list[str],
        address: str = "",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> Listing:
        listing = Listing(
            id=str(uuid.uuid4()),
            seller_id=seller_id,
            title=title,
            description=description,
            category=category,
            duration_minutes=duration_minutes,
            price_paise=price_paise,
            location_type=location_type,
            city=city,
            address=address,
            latitude=latitude,
            longitude=longitude,
            languages=languages,
        )
        self._listings[listing.id] = listing
        self._photos[listing.id] = []
        return listing

    def get_by_id(self, listing_id: str) -> Optional[Listing]:
        listing = self._listings.get(listing_id)
        if listing and listing.status != ListingStatus.deleted:
            listing.photos = self._photos.get(listing_id, [])
        return listing if (listing and listing.status != ListingStatus.deleted) else None

    def list_by_seller(self, seller_id: str) -> list[Listing]:
        results = [
            l for l in self._listings.values()
            if l.seller_id == seller_id and l.status != ListingStatus.deleted
        ]
        for l in results:
            l.photos = self._photos.get(l.id, [])
        return results

    def update(self, listing_id: str, **fields) -> Optional[Listing]:
        listing = self._listings.get(listing_id)
        if listing is None or listing.status == ListingStatus.deleted:
            return None
        allowed = {
            "title", "description", "category", "duration_minutes",
            "price_paise", "location_type", "city", "languages", "status", "address",
            "latitude", "longitude",
        }
        for k, v in fields.items():
            if k in allowed:
                setattr(listing, k, v)
        listing.photos = self._photos.get(listing_id, [])
        return listing

    def delete(self, listing_id: str) -> bool:
        listing = self._listings.get(listing_id)
        if listing is None:
            return False
        listing.status = ListingStatus.deleted
        return True

    def add_photo(self, listing_id: str, url: str, position: int = 0) -> Optional[ListingPhoto]:
        if listing_id not in self._listings:
            return None
        existing = self._photos.get(listing_id, [])
        if len(existing) >= 10:
            return None  # max 10 photos per PRD
        photo = ListingPhoto(
            id=str(uuid.uuid4()),
            listing_id=listing_id,
            url=url,
            position=position,
        )
        existing.append(photo)
        self._photos[listing_id] = existing
        return photo

    def search(
        self,
        keyword: Optional[str] = None,
        category: Optional[SkillCategory] = None,
        city: Optional[str] = None,
        min_price_paise: Optional[int] = None,
        max_price_paise: Optional[int] = None,
        min_rating: Optional[float] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Listing]:
        results = [
            l for l in self._listings.values()
            if l.status == ListingStatus.active
        ]
        if keyword:
            kw = keyword.lower()
            results = [
                l for l in results
                if kw in l.title.lower() or kw in l.description.lower()
            ]
        if category:
            results = [l for l in results if l.category == category]
        if city:
            results = [l for l in results if l.city.lower() == city.lower()]
        if min_price_paise is not None:
            results = [l for l in results if l.price_paise >= min_price_paise]
        if max_price_paise is not None:
            results = [l for l in results if l.price_paise <= max_price_paise]
        if min_rating is not None:
            results = [l for l in results if l.avg_rating is not None and l.avg_rating >= min_rating]
        for l in results:
            l.photos = self._photos.get(l.id, [])
        return results[offset: offset + limit]

    def update_rating(self, listing_id: str, avg_rating: float, review_count: int) -> None:
        listing = self._listings.get(listing_id)
        if listing:
            listing.avg_rating = avg_rating
            listing.review_count = review_count
