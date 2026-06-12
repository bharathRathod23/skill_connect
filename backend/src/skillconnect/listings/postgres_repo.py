"""
Postgres-backed ListingRepo implementation (listings + listing_photos, V2).
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from skillconnect.listings.listing_repo import ListingRepo
from skillconnect.listings.models import (
    Listing,
    ListingPhoto,
    ListingStatus,
    LocationType,
    SkillCategory,
)

_COLUMNS = (
    "id, seller_id, title, description, category, duration_minutes, "
    "price_paise, location_type, city, address, latitude, longitude, languages, status, avg_rating, review_count"
)

_UPDATABLE = {
    "title", "description", "category", "duration_minutes",
    "price_paise", "location_type", "city", "languages", "status", "address",
    "latitude", "longitude",
}
_ENUM_CASTS = {"category": "skill_category", "location_type": "location_type", "status": "listing_status"}


def _row_to_listing(row) -> Listing:
    return Listing(
        id=str(row.id),
        seller_id=str(row.seller_id),
        title=row.title,
        description=row.description,
        category=SkillCategory(row.category),
        duration_minutes=row.duration_minutes,
        price_paise=row.price_paise,
        location_type=LocationType(row.location_type),
        city=row.city,
        address=row.address,
        latitude=row.latitude,
        longitude=row.longitude,
        languages=list(row.languages or []),
        status=ListingStatus(row.status),
        avg_rating=float(row.avg_rating) if row.avg_rating is not None else None,
        review_count=row.review_count,
    )


def _row_to_photo(row) -> ListingPhoto:
    return ListingPhoto(
        id=str(row.id), listing_id=str(row.listing_id), url=row.url, position=row.position
    )


class PostgresListingRepo(ListingRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    # ── internals ──────────────────────────────────────────────────────────

    def _photos_for(self, conn: Connection, listing_id: str) -> list[ListingPhoto]:
        rows = conn.execute(
            text(
                "SELECT id, listing_id, url, position FROM listing_photos "
                "WHERE listing_id = CAST(:lid AS uuid) ORDER BY position, created_at"
            ),
            {"lid": listing_id},
        ).all()
        return [_row_to_photo(r) for r in rows]

    # ── ListingRepo interface ──────────────────────────────────────────────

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
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO listings (seller_id, title, description, category, "
                    "duration_minutes, price_paise, location_type, city, address, latitude, longitude, languages) "
                    "VALUES (CAST(:seller_id AS uuid), :title, :description, "
                    "CAST(:category AS skill_category), :duration_minutes, :price_paise, "
                    "CAST(:location_type AS location_type), :city, :address, :latitude, :longitude, :languages) "
                    f"RETURNING {_COLUMNS}"
                ),
                {
                    "seller_id": seller_id,
                    "title": title,
                    "description": description,
                    "category": category.value,
                    "duration_minutes": duration_minutes,
                    "price_paise": price_paise,
                    "location_type": location_type.value,
                    "city": city,
                    "address": address,
                    "latitude": latitude,
                    "longitude": longitude,
                    "languages": languages,
                },
            ).one()
        return _row_to_listing(row)

    def get_by_id(self, listing_id: str) -> Optional[Listing]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    f"SELECT {_COLUMNS} FROM listings "
                    "WHERE id = CAST(:id AS uuid) AND status != 'deleted'"
                ),
                {"id": listing_id},
            ).one_or_none()
            if row is None:
                return None
            listing = _row_to_listing(row)
            listing.photos = self._photos_for(conn, listing.id)
        return listing

    def list_by_seller(self, seller_id: str) -> list[Listing]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                text(
                    f"SELECT {_COLUMNS} FROM listings "
                    "WHERE seller_id = CAST(:sid AS uuid) AND status != 'deleted' "
                    "ORDER BY created_at"
                ),
                {"sid": seller_id},
            ).all()
            listings = [_row_to_listing(r) for r in rows]
            for listing in listings:
                listing.photos = self._photos_for(conn, listing.id)
        return listings

    def update(self, listing_id: str, **fields) -> Optional[Listing]:
        updates = {k: v for k, v in fields.items() if k in _UPDATABLE}
        if not updates:
            return self.get_by_id(listing_id)

        set_clauses = []
        params: dict = {"id": listing_id}
        for key, value in updates.items():
            if key in _ENUM_CASTS:
                set_clauses.append(f"{key} = CAST(:{key} AS {_ENUM_CASTS[key]})")
                params[key] = value.value if hasattr(value, "value") else value
            else:
                set_clauses.append(f"{key} = :{key}")
                params[key] = value
        set_clauses.append("updated_at = NOW()")

        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    f"UPDATE listings SET {', '.join(set_clauses)} "
                    "WHERE id = CAST(:id AS uuid) AND status != 'deleted' "
                    f"RETURNING {_COLUMNS}"
                ),
                params,
            ).one_or_none()
            if row is None:
                return None
            listing = _row_to_listing(row)
            listing.photos = self._photos_for(conn, listing.id)
        return listing

    def delete(self, listing_id: str) -> bool:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE listings SET status = 'deleted', updated_at = NOW() "
                    "WHERE id = CAST(:id AS uuid) RETURNING id"
                ),
                {"id": listing_id},
            ).one_or_none()
        return row is not None

    def add_photo(self, listing_id: str, url: str, position: int = 0) -> Optional[ListingPhoto]:
        with self._engine.begin() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM listings WHERE id = CAST(:id AS uuid)"),
                {"id": listing_id},
            ).one_or_none()
            if exists is None:
                return None
            count = conn.execute(
                text("SELECT COUNT(*) FROM listing_photos WHERE listing_id = CAST(:id AS uuid)"),
                {"id": listing_id},
            ).scalar_one()
            if count >= 10:  # max 10 photos per PRD
                return None
            row = conn.execute(
                text(
                    "INSERT INTO listing_photos (listing_id, url, position) "
                    "VALUES (CAST(:lid AS uuid), :url, :position) "
                    "RETURNING id, listing_id, url, position"
                ),
                {"lid": listing_id, "url": url, "position": position},
            ).one()
        return _row_to_photo(row)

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
        clauses = ["status = 'active'"]
        params: dict = {"limit": limit, "offset": offset}
        if keyword:
            clauses.append("(title ILIKE :kw OR description ILIKE :kw)")
            params["kw"] = f"%{keyword}%"
        if category:
            clauses.append("category = CAST(:category AS skill_category)")
            params["category"] = category.value
        if city:
            clauses.append("LOWER(city) = LOWER(:city)")
            params["city"] = city
        if min_price_paise is not None:
            clauses.append("price_paise >= :min_price")
            params["min_price"] = min_price_paise
        if max_price_paise is not None:
            clauses.append("price_paise <= :max_price")
            params["max_price"] = max_price_paise
        if min_rating is not None:
            clauses.append("avg_rating IS NOT NULL AND avg_rating >= :min_rating")
            params["min_rating"] = min_rating

        with self._engine.begin() as conn:
            rows = conn.execute(
                text(
                    f"SELECT {_COLUMNS} FROM listings WHERE {' AND '.join(clauses)} "
                    "ORDER BY created_at LIMIT :limit OFFSET :offset"
                ),
                params,
            ).all()
            listings = [_row_to_listing(r) for r in rows]
            for listing in listings:
                listing.photos = self._photos_for(conn, listing.id)
        return listings

    def update_rating(self, listing_id: str, avg_rating: float, review_count: int) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE listings SET avg_rating = :avg, review_count = :count, "
                    "updated_at = NOW() WHERE id = CAST(:id AS uuid)"
                ),
                {"avg": avg_rating, "count": review_count, "id": listing_id},
            )
