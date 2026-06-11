"""
FastAPI router for Trust & Safety.

Endpoints
---------
POST /api/v1/reports                             — file a report (201)
POST /api/v1/disputes                            — open a dispute (201)
GET  /api/v1/disputes/{dispute_id}               — get dispute detail
POST /api/v1/strikes                             — admin: add a strike (201)
GET  /api/v1/strikes/{user_id}                   — get all strikes for a user
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from skillconnect.auth import current_user, require_admin, require_owner
from skillconnect.trust.models import DisputeStatus, ReportReason, StrikeReason
from skillconnect.trust.trust_repo import TrustRepo


# ── request / response schemas ─────────────────────────────────────────────────

class FileReportBody(BaseModel):
    reporter_id: str
    reported_id: str
    reason: ReportReason
    details: str


class CreateDisputeBody(BaseModel):
    booking_id: str
    raised_by: str
    description: str
    evidence_urls: list[str] = []


class AddStrikeBody(BaseModel):
    user_id: str
    reason: StrikeReason
    note: str


# ── helpers ────────────────────────────────────────────────────────────────────

def _report_response(report) -> dict:
    return {
        "report_id": report.id,
        "reporter_id": report.reporter_id,
        "reported_id": report.reported_id,
        "reason": report.reason,
        "details": report.details,
        "created_at": report.created_at,
    }


def _dispute_response(dispute) -> dict:
    return {
        "dispute_id": dispute.id,
        "booking_id": dispute.booking_id,
        "raised_by": dispute.raised_by,
        "description": dispute.description,
        "evidence_urls": dispute.evidence_urls,
        "status": dispute.status,
        "resolution_note": dispute.resolution_note,
        "created_at": dispute.created_at,
    }


def _strike_response(strike) -> dict:
    return {
        "strike_id": strike.id,
        "user_id": strike.user_id,
        "reason": strike.reason,
        "note": strike.note,
        "suspended": strike.suspended,
        "created_at": strike.created_at,
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_trust_router(trust_repo: TrustRepo) -> APIRouter:
    router = APIRouter(tags=["trust"])

    @router.post("/api/v1/reports", status_code=201)
    def file_report(body: FileReportBody, caller: str = Depends(current_user)):
        require_owner(caller, body.reporter_id, "report")
        report = trust_repo.file_report(
            reporter_id=body.reporter_id,
            reported_id=body.reported_id,
            reason=body.reason,
            details=body.details,
        )
        return _report_response(report)

    @router.post("/api/v1/disputes", status_code=201)
    def create_dispute(body: CreateDisputeBody, caller: str = Depends(current_user)):
        require_owner(caller, body.raised_by, "dispute")
        dispute = trust_repo.create_dispute(
            booking_id=body.booking_id,
            raised_by=body.raised_by,
            description=body.description,
            evidence_urls=body.evidence_urls,
        )
        return _dispute_response(dispute)

    @router.get("/api/v1/disputes/{dispute_id}")
    def get_dispute(dispute_id: str, caller: str = Depends(current_user)):
        dispute = trust_repo.get_dispute(dispute_id)
        if dispute is None:
            raise HTTPException(status_code=404, detail="Dispute not found.")
        require_owner(caller, dispute.raised_by, "dispute")
        return _dispute_response(dispute)

    @router.post("/api/v1/strikes", status_code=201)
    def add_strike(body: AddStrikeBody, _: None = Depends(require_admin)):
        strike = trust_repo.add_strike(
            user_id=body.user_id,
            reason=body.reason,
            note=body.note,
        )
        return {"strike": _strike_response(strike), "suspended": strike.suspended}

    @router.get("/api/v1/strikes/{user_id}")
    def get_strikes(user_id: str, caller: str = Depends(current_user)):
        require_owner(caller, user_id, "strike record")
        strikes = trust_repo.get_strikes(user_id)
        return {"user_id": user_id, "strikes": [_strike_response(s) for s in strikes]}

    return router
