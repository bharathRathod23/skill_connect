"""
Trust & Safety domain models and enums.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ReportReason(str, Enum):
    inappropriate_behaviour = "inappropriate_behaviour"
    fraudulent_listing = "fraudulent_listing"
    safety_concern = "safety_concern"
    other = "other"


class DisputeStatus(str, Enum):
    open = "open"
    under_review = "under_review"
    resolved_buyer = "resolved_buyer"
    resolved_seller = "resolved_seller"
    closed = "closed"


class StrikeReason(str, Enum):
    policy_violation = "policy_violation"
    fraudulent_activity = "fraudulent_activity"
    safety_violation = "safety_violation"


@dataclass
class Report:
    id: str
    reporter_id: str
    reported_id: str       # user or listing id
    reason: ReportReason
    details: str
    created_at: str


@dataclass
class Strike:
    id: str
    user_id: str
    reason: StrikeReason
    note: str
    created_at: str
    suspended: bool = False


@dataclass
class Dispute:
    id: str
    booking_id: str
    raised_by: str
    description: str
    evidence_urls: list[str]
    status: DisputeStatus = DisputeStatus.open
    resolution_note: str = ""
    created_at: str = ""
