"""
Revenue repository abstraction + in-memory implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone

from skillconnect.revenue.models import (
    FREE_LISTING_LIMIT,
    Subscription,
    SubscriptionTier,
)


class RevenueRepo(ABC):
    @abstractmethod
    def get_subscription(self, seller_id: str) -> Subscription: ...

    @abstractmethod
    def upgrade_to_pro(self, seller_id: str) -> Subscription: ...

    @abstractmethod
    def can_create_listing(self, seller_id: str) -> bool: ...

    @abstractmethod
    def increment_listing_count(self, seller_id: str) -> None: ...

    @abstractmethod
    def decrement_listing_count(self, seller_id: str) -> None: ...


class InMemoryRevenueRepo(RevenueRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._subscriptions: dict[str, Subscription] = {}

    def get_subscription(self, seller_id: str) -> Subscription:
        if seller_id not in self._subscriptions:
            self._subscriptions[seller_id] = Subscription(
                id=str(uuid.uuid4()),
                seller_id=seller_id,
            )
        return self._subscriptions[seller_id]

    def upgrade_to_pro(self, seller_id: str) -> Subscription:
        sub = self.get_subscription(seller_id)
        now = datetime.now(timezone.utc)
        sub.tier = SubscriptionTier.pro
        sub.started_at = now.isoformat()
        sub.expires_at = (now + timedelta(days=30)).isoformat()
        return sub

    def can_create_listing(self, seller_id: str) -> bool:
        sub = self.get_subscription(seller_id)
        if sub.tier == SubscriptionTier.pro:
            return True
        return sub.active_listings_count < FREE_LISTING_LIMIT

    def increment_listing_count(self, seller_id: str) -> None:
        sub = self.get_subscription(seller_id)
        sub.active_listings_count += 1

    def decrement_listing_count(self, seller_id: str) -> None:
        sub = self.get_subscription(seller_id)
        if sub.active_listings_count > 0:
            sub.active_listings_count -= 1
