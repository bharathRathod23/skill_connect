"""
Postgres-backed TrustRepo (reports, strikes, disputes — V7).
"""
from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.trust.models import (
    Dispute,
    DisputeStatus,
    Report,
    ReportReason,
    Strike,
    StrikeReason,
)
from skillconnect.trust.trust_repo import _SUSPENSION_THRESHOLD, TrustRepo

_STRIKE_COLUMNS = "id, user_id, reason, note, suspended, created_at"
_DISPUTE_COLUMNS = "id, booking_id, raised_by, description, evidence_urls, status, resolution_note, created_at"


def _row_to_strike(row) -> Strike:
    return Strike(
        id=row.id,
        user_id=row.user_id,
        reason=StrikeReason(row.reason),
        note=row.note,
        created_at=row.created_at.isoformat(),
        suspended=row.suspended,
    )


def _row_to_dispute(row) -> Dispute:
    return Dispute(
        id=row.id,
        booking_id=row.booking_id,
        raised_by=row.raised_by,
        description=row.description,
        evidence_urls=list(row.evidence_urls or []),
        status=DisputeStatus(row.status),
        resolution_note=row.resolution_note,
        created_at=row.created_at.isoformat(),
    )


class PostgresTrustRepo(TrustRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def file_report(
        self,
        reporter_id: str,
        reported_id: str,
        reason: ReportReason,
        details: str,
    ) -> Report:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO reports (id, reporter_id, reported_id, reason, details) "
                    "VALUES (:id, :reporter_id, :reported_id, :reason, :details) "
                    "RETURNING id, reporter_id, reported_id, reason, details, created_at"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "reporter_id": reporter_id,
                    "reported_id": reported_id,
                    "reason": reason.value,
                    "details": details,
                },
            ).one()
        return Report(
            id=row.id,
            reporter_id=row.reporter_id,
            reported_id=row.reported_id,
            reason=ReportReason(row.reason),
            details=row.details,
            created_at=row.created_at.isoformat(),
        )

    def add_strike(self, user_id: str, reason: StrikeReason, note: str) -> Strike:
        """Insert the strike; if the user has reached the suspension threshold,
        mark this strike suspended — both in one transaction."""
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO strikes (id, user_id, reason, note) "
                    "VALUES (:id, :user_id, :reason, :note) "
                    f"RETURNING {_STRIKE_COLUMNS}"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "user_id": user_id,
                    "reason": reason.value,
                    "note": note,
                },
            ).one()
            count = conn.execute(
                text("SELECT COUNT(*) FROM strikes WHERE user_id = :uid"),
                {"uid": user_id},
            ).scalar_one()
            if count >= _SUSPENSION_THRESHOLD:
                row = conn.execute(
                    text(
                        "UPDATE strikes SET suspended = TRUE WHERE id = :id "
                        f"RETURNING {_STRIKE_COLUMNS}"
                    ),
                    {"id": row.id},
                ).one()
        return _row_to_strike(row)

    def get_strikes(self, user_id: str) -> list[Strike]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                text(
                    f"SELECT {_STRIKE_COLUMNS} FROM strikes "
                    "WHERE user_id = :uid ORDER BY created_at"
                ),
                {"uid": user_id},
            ).all()
        return [_row_to_strike(r) for r in rows]

    def create_dispute(
        self,
        booking_id: str,
        raised_by: str,
        description: str,
        evidence_urls: list[str],
    ) -> Dispute:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO disputes (id, booking_id, raised_by, description, evidence_urls) "
                    "VALUES (:id, :booking_id, :raised_by, :description, :evidence_urls) "
                    f"RETURNING {_DISPUTE_COLUMNS}"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "booking_id": booking_id,
                    "raised_by": raised_by,
                    "description": description,
                    "evidence_urls": list(evidence_urls),
                },
            ).one()
        return _row_to_dispute(row)

    def resolve_dispute(
        self,
        dispute_id: str,
        status: DisputeStatus,
        resolution_note: str,
    ) -> Optional[Dispute]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE disputes SET status = :status, resolution_note = :note "
                    f"WHERE id = :id RETURNING {_DISPUTE_COLUMNS}"
                ),
                {"status": status.value, "note": resolution_note, "id": dispute_id},
            ).one_or_none()
        return _row_to_dispute(row) if row else None

    def get_dispute(self, dispute_id: str) -> Optional[Dispute]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_DISPUTE_COLUMNS} FROM disputes WHERE id = :id"),
                {"id": dispute_id},
            ).one_or_none()
        return _row_to_dispute(row) if row else None
