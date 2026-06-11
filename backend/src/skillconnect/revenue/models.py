from enum import Enum
from dataclasses import dataclass, field

class SubscriptionTier(str, Enum):
    free = "free"
    pro = "pro"

@dataclass
class Subscription:
    id: str
    seller_id: str
    tier: SubscriptionTier = SubscriptionTier.free
    active_listings_count: int = 0
    started_at: str = ""   # ISO datetime
    expires_at: str = ""   # ISO datetime, empty = never (free tier)

FREE_LISTING_LIMIT = 5
PRO_MONTHLY_PAISE = 29900   # INR 299
