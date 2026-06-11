"""
Postgres-backed RevenueRepo (subscriptions table, V8).
"""
from __future__ import annotations

import uuid

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.revenue.models import (
    FREE_LISTING_LIMIT,
    Subscription,
    SubscriptionTier,
)
from skillconnect.revenue.revenue_repo import RevenueRepo

_COLUMNS = "id, seller_id, tier, active_listings_count, started_at, expires_at"


def _row_to_subscription(row) -> Subscription:
    return Subscription(
        id=str(row.id),
        seller_id=str(row.seller_id),
        tier=SubscriptionTier(row.tier),
        active_listings_count=row.active_listings_count,
        started_at=row.started_at.isoformat() if row.started_at else "",
        expires_at=row.expires_at.isoformat() if row.expires_at else "",
    )


class PostgresRevenueRepo(RevenueRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def get_subscription(self, seller_id: str) -> Subscription:
        """Get-or-create (free tier) — concurrency-safe via ON CONFLICT."""
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO subscriptions (id, seller_id) "
                    "VALUES (CAST(:id AS uuid), CAST(:sid AS uuid)) "
                    "ON CONFLICT (seller_id) DO NOTHING"
                ),
                {"id": str(uuid.uuid4()), "sid": seller_id},
            )
            row = conn.execute(
                text(f"SELECT {_COLUMNS} FROM subscriptions WHERE seller_id = CAST(:sid AS uuid)"),
                {"sid": seller_id},
            ).one()
        return _row_to_subscription(row)

    def upgrade_to_pro(self, seller_id: str) -> Subscription:
        self.get_subscription(seller_id)  # ensure the row exists
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE subscriptions SET tier = 'pro', started_at = NOW(), "
                    "expires_at = NOW() + INTERVAL '30 days' "
                    "WHERE seller_id = CAST(:sid AS uuid) "
                    f"RETURNING {_COLUMNS}"
                ),
                {"sid": seller_id},
            ).one()
        return _row_to_subscription(row)

    def can_create_listing(self, seller_id: str) -> bool:
        sub = self.get_subscription(seller_id)
        if sub.tier == SubscriptionTier.pro:
            return True
        return sub.active_listings_count < FREE_LISTING_LIMIT

    def increment_listing_count(self, seller_id: str) -> None:
        self.get_subscription(seller_id)
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE subscriptions SET active_listings_count = active_listings_count + 1 "
                    "WHERE seller_id = CAST(:sid AS uuid)"
                ),
                {"sid": seller_id},
            )

    def decrement_listing_count(self, seller_id: str) -> None:
        self.get_subscription(seller_id)
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE subscriptions SET active_listings_count = "
                    "GREATEST(active_listings_count - 1, 0) "
                    "WHERE seller_id = CAST(:sid AS uuid)"
                ),
                {"sid": seller_id},
            )
