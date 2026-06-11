"""
FastAPI router for payments.

Endpoints
---------
POST /api/v1/payments/initiate              — initiate a payment (idempotent per booking)
POST /api/v1/payments/{payment_id}/confirm  — confirm and move to escrow, generate invoice
POST /api/v1/payments/{payment_id}/release  — release funds to seller
POST /api/v1/payments/refund                — refund a payment
POST /api/v1/payments/webhook               — Razorpay event webhook (HMAC-verified)
GET  /api/v1/payments/{payment_id}          — get payment by id
GET  /api/v1/payments/booking/{booking_id}  — get payment by booking
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, field_validator

from skillconnect.auth import current_user, require_owner, require_party
from skillconnect.payments.invoice import generate_invoice
from skillconnect.payments.models import PaymentMethod, PaymentStatus, RefundStatus
from skillconnect.payments.payment_gateway import (
    PaymentGateway,
    PaymentGatewayError,
    verify_webhook_signature,
)
from skillconnect.payments.payment_repo import PaymentRepo


# ── request / response schemas ─────────────────────────────────────────────────

class InitiatePaymentBody(BaseModel):
    booking_id: str
    buyer_id: str
    seller_id: str
    amount_paise: int
    method: PaymentMethod

    @field_validator("amount_paise")
    @classmethod
    def positive_amount(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("amount_paise must be > 0")
        return v


class RefundBody(BaseModel):
    payment_id: str


# ── helpers ────────────────────────────────────────────────────────────────────

def _payment_response(payment) -> dict:
    return {
        "payment_id": payment.id,
        "booking_id": payment.booking_id,
        "buyer_id": payment.buyer_id,
        "seller_id": payment.seller_id,
        "amount_paise": payment.amount_paise,
        "method": payment.method,
        "status": payment.status,
        "gateway_ref": payment.gateway_ref,
        "platform_commission_paise": payment.platform_commission_paise,
        "seller_payout_paise": payment.seller_payout_paise,
        "refund_status": payment.refund_status,
        "gst_invoice_number": payment.gst_invoice_number,
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_payments_router(
    payment_repo: PaymentRepo,
    payment_gateway: PaymentGateway,
    webhook_secret: str | None = None,
) -> APIRouter:
    router = APIRouter(tags=["payments"])

    @router.post("/api/v1/payments/initiate", status_code=201)
    def initiate_payment(
        body: InitiatePaymentBody, response: Response, caller: str = Depends(current_user)
    ):
        require_owner(caller, body.buyer_id, "payment")
        # Idempotency: one live payment per booking. Re-initiating returns
        # the existing record instead of double-charging.
        existing = payment_repo.get_by_booking(body.booking_id)
        if existing is not None and existing.status != PaymentStatus.failed:
            response.status_code = 200
            return _payment_response(existing)

        try:
            gateway_result = payment_gateway.initiate(
                amount_paise=body.amount_paise,
                method=body.method.value,
                booking_id=body.booking_id,
            )
        except PaymentGatewayError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        payment = payment_repo.create(
            booking_id=body.booking_id,
            buyer_id=body.buyer_id,
            seller_id=body.seller_id,
            amount_paise=body.amount_paise,
            method=body.method,
            gateway_ref=gateway_result["gateway_ref"],
        )
        return _payment_response(payment)

    @router.post("/api/v1/payments/{payment_id}/confirm")
    def confirm_payment(payment_id: str, caller: str = Depends(current_user)):
        payment = payment_repo.get_by_id(payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found.")
        require_owner(caller, payment.buyer_id, "payment")
        if payment.status != PaymentStatus.initiated:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot confirm a payment with status '{payment.status}'.",
            )
        try:
            confirmed = payment_gateway.confirm(payment.gateway_ref)
        except PaymentGatewayError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        if not confirmed:
            payment_repo.update_status(payment_id, PaymentStatus.failed)
            raise HTTPException(status_code=502, detail="Gateway failed to confirm payment.")

        payment = payment_repo.update_status(payment_id, PaymentStatus.held_in_escrow)

        invoice = generate_invoice(payment, payment.booking_id, payment.buyer_id)
        payment = payment_repo.set_invoice(payment_id, invoice.invoice_number)

        return _payment_response(payment)

    @router.post("/api/v1/payments/{payment_id}/release")
    def release_payment(payment_id: str, caller: str = Depends(current_user)):
        payment = payment_repo.get_by_id(payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found.")
        require_owner(caller, payment.seller_id, "payout")
        if payment.status != PaymentStatus.held_in_escrow:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot release a payment with status '{payment.status}'.",
            )
        payment = payment_repo.update_status(payment_id, PaymentStatus.released_to_seller)
        return _payment_response(payment)

    @router.post("/api/v1/payments/refund")
    def refund_payment(body: RefundBody, caller: str = Depends(current_user)):
        payment = payment_repo.get_by_id(body.payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found.")
        require_owner(caller, payment.buyer_id, "payment")
        if payment.status not in (PaymentStatus.held_in_escrow, PaymentStatus.initiated):
            raise HTTPException(
                status_code=400,
                detail=f"Cannot refund a payment with status '{payment.status}'.",
            )
        try:
            refunded = payment_gateway.refund(payment.gateway_ref)
        except PaymentGatewayError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        if not refunded:
            raise HTTPException(status_code=502, detail="Gateway failed to process refund.")

        payment_repo.set_refund_status(body.payment_id, RefundStatus.requested)
        payment = payment_repo.update_status(body.payment_id, PaymentStatus.refunded)
        payment = payment_repo.set_refund_status(body.payment_id, RefundStatus.processed)

        return _payment_response(payment)

    @router.post("/api/v1/payments/webhook")
    async def razorpay_webhook(request: Request):
        """
        Razorpay event webhook. Signature verification is mandatory
        (PRD payments-escrow constraint); events are processed idempotently
        so gateway retries can never double-apply a transition.
        """
        if not webhook_secret:
            raise HTTPException(status_code=503, detail="Payment webhook is not configured.")

        body = await request.body()
        signature = request.headers.get("X-Razorpay-Signature", "")
        if not verify_webhook_signature(body, signature, webhook_secret):
            raise HTTPException(status_code=401, detail="Invalid webhook signature.")

        try:
            event = await request.json()
        except Exception:  # noqa: BLE001 — malformed JSON from gateway
            raise HTTPException(status_code=400, detail="Malformed webhook payload.")

        event_type = event.get("event", "")
        payment_entity = (
            event.get("payload", {}).get("payment", {}).get("entity", {})
        )
        order_id = payment_entity.get("order_id", "")
        if not order_id:
            return {"status": "ignored", "reason": "no order_id in payload"}

        payment = payment_repo.get_by_gateway_ref(order_id)
        if payment is None:
            return {"status": "ignored", "reason": "unknown gateway_ref"}

        if event_type == "payment.captured":
            if payment.status == PaymentStatus.initiated:
                payment = payment_repo.update_status(payment.id, PaymentStatus.held_in_escrow)
                invoice = generate_invoice(payment, payment.booking_id, payment.buyer_id)
                payment_repo.set_invoice(payment.id, invoice.invoice_number)
                return {"status": "processed", "payment_status": PaymentStatus.held_in_escrow}
            return {"status": "ok", "reason": "already processed"}

        if event_type == "payment.failed":
            if payment.status == PaymentStatus.initiated:
                payment_repo.update_status(payment.id, PaymentStatus.failed)
                return {"status": "processed", "payment_status": PaymentStatus.failed}
            return {"status": "ok", "reason": "already processed"}

        if event_type == "refund.processed":
            if payment.status in (PaymentStatus.held_in_escrow, PaymentStatus.refunded):
                payment_repo.update_status(payment.id, PaymentStatus.refunded)
                payment_repo.set_refund_status(payment.id, RefundStatus.processed)
                return {"status": "processed", "payment_status": PaymentStatus.refunded}
            return {"status": "ok", "reason": "already processed"}

        return {"status": "ignored", "reason": f"unhandled event '{event_type}'"}

    @router.get("/api/v1/payments/booking/{booking_id}")
    def get_payment_by_booking(booking_id: str, caller: str = Depends(current_user)):
        payment = payment_repo.get_by_booking(booking_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found for booking.")
        require_party(caller, payment.buyer_id, payment.seller_id, what="payment")
        return _payment_response(payment)

    @router.get("/api/v1/payments/{payment_id}")
    def get_payment(payment_id: str, caller: str = Depends(current_user)):
        payment = payment_repo.get_by_id(payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Payment not found.")
        require_party(caller, payment.buyer_id, payment.seller_id, what="payment")
        return _payment_response(payment)

    return router
