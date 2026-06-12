"""
Listing domain models and enums.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SkillCategory(str, Enum):
    cooking = "cooking"
    fitness = "fitness"
    beauty_salon = "beauty_salon"
    music_dance = "music_dance"
    academic_tutoring = "academic_tutoring"
    photography = "photography"
    craft_hobby = "craft_hobby"
    other = "other"


class LocationType(str, Enum):
    buyer_home = "buyer_home"
    seller_location = "seller_location"
    online = "online"


class ListingStatus(str, Enum):
    draft = "draft"
    active = "active"
    suspended = "suspended"
    deleted = "deleted"


@dataclass
class ListingPhoto:
    id: str
    listing_id: str
    url: str
    position: int = 0


@dataclass
class Listing:
    id: str
    seller_id: str
    title: str
    description: str
    category: SkillCategory
    duration_minutes: int
    price_paise: int          # stored in paise; display as INR = price_paise / 100
    location_type: LocationType
    city: str
    address: str = ''   # required when location_type == seller_location
    latitude: Optional[float] = None    # exact pin for the address (optional)
    longitude: Optional[float] = None
    languages: list[str] = field(default_factory=list)
    status: ListingStatus = ListingStatus.active
    avg_rating: Optional[float] = None
    review_count: int = 0
    photos: list[ListingPhoto] = field(default_factory=list)

    @property
    def price_inr(self) -> float:
        return self.price_paise / 100
