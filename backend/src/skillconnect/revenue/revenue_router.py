"""
Revenue router — subscription management endpoints.
"""
from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from skillconnect.revenue.models import PRO_MONTHLY_PAISE
from skillconnect.revenue.revenue_repo import RevenueRepo


def build_revenue_router(revenue_repo: RevenueRepo) -> APIRouter:
    router = APIRouter(prefix="/api/v1/revenue", tags=["revenue"])

    @router.get("/subscription/{seller_id}")
    def get_subscription(seller_id: str):
        sub = revenue_repo.get_subscription(seller_id)
        return asdict(sub)

    @router.post("/subscription/{seller_id}/upgrade")
    def upgrade_to_pro(seller_id: str):
        sub = revenue_repo.upgrade_to_pro(seller_id)
        return {
            "subscription": asdict(sub),
            "amount_charged_paise": PRO_MONTHLY_PAISE,
            "invoice": "Stub — integrate Razorpay for production",
        }

    return router
