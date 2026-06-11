"""
Trust & Safety repository abstraction + in-memory implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Optional

from skillconnect.trust.models import (
    Dispute,
    DisputeStatus,
    Report,
    ReportReason,
    Strike,
    StrikeReason,
)

_SUSPENSION_THRESHOLD = 3


class TrustRepo(ABC):
    @abstractmethod
    def file_report(
        self,
        reporter_id: str,
        reported_id: str,
        reason: ReportReason,
        details: str,
    ) -> Report: ...

    @abstractmethod
    def add_strike(self, user_id: str, reason: StrikeReason, note: str) -> Strike: ...

    @abstractmethod
    def get_strikes(self, user_id: str) -> list[Strike]: ...

    @abstractmethod
    def create_dispute(
        self,
        booking_id: str,
        raised_by: str,
        description: str,
        evidence_urls: list[str],
    ) -> Dispute: ...

    @abstractmethod
    def resolve_dispute(
        self,
        dispute_id: str,
        status: DisputeStatus,
        resolution_note: str,
    ) -> Optional[Dispute]: ...

    @abstractmethod
    def get_dispute(self, dispute_id: str) -> Optional[Dispute]: ...


class InMemoryTrustRepo(TrustRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._reports: dict[str, Report] = {}
        self._strikes: dict[str, list[Strike]] = {}   # user_id -> list[Strike]
        self._disputes: dict[str, Dispute] = {}

    def file_report(
        self,
        reporter_id: str,
        reported_id: str,
        reason: ReportReason,
        details: str,
    ) -> Report:
        report = Report(
            id=str(uuid.uuid4()),
            reporter_id=reporter_id,
            reported_id=reported_id,
            reason=reason,
            details=details,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._reports[report.id] = report
        return report

    def add_strike(self, user_id: str, reason: StrikeReason, note: str) -> Strike:
        strike = Strike(
            id=str(uuid.uuid4()),
            user_id=user_id,
            reason=reason,
            note=note,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._strikes.setdefault(user_id, []).append(strike)
        if len(self._strikes[user_id]) >= _SUSPENSION_THRESHOLD:
            strike.suspended = True
        return strike

    def get_strikes(self, user_id: str) -> list[Strike]:
        return list(self._strikes.get(user_id, []))

    def create_dispute(
        self,
        booking_id: str,
        raised_by: str,
        description: str,
        evidence_urls: list[str],
    ) -> Dispute:
        dispute = Dispute(
            id=str(uuid.uuid4()),
            booking_id=booking_id,
            raised_by=raised_by,
            description=description,
            evidence_urls=list(evidence_urls),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self._disputes[dispute.id] = dispute
        return dispute

    def resolve_dispute(
        self,
        dispute_id: str,
        status: DisputeStatus,
        resolution_note: str,
    ) -> Optional[Dispute]:
        dispute = self._disputes.get(dispute_id)
        if dispute is None:
            return None
        dispute.status = status
        dispute.resolution_note = resolution_note
        return dispute

    def get_dispute(self, dispute_id: str) -> Optional[Dispute]:
        return self._disputes.get(dispute_id)
