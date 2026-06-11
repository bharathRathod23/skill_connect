"""
FastAPI router for in-app chat.

Endpoints
---------
GET  /api/v1/chat/{booking_id}                   — list messages for a booking
POST /api/v1/chat/{booking_id}/messages           — send a message
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from skillconnect.auth import current_user, require_owner, require_party
from skillconnect.booking.booking_repo import BookingRepo
from skillconnect.chat.chat_repo import ChatRepo


# ── request / response schemas ─────────────────────────────────────────────────

class SendMessageBody(BaseModel):
    sender_id: str
    text: str


# ── helpers ────────────────────────────────────────────────────────────────────

def _message_response(msg) -> dict:
    return {
        "message_id": msg.id,
        "booking_id": msg.booking_id,
        "sender_id": msg.sender_id,
        "text": msg.text,
        "sent_at": msg.sent_at,
        "is_system": msg.is_system,
    }


# ── router factory ─────────────────────────────────────────────────────────────

def build_chat_router(chat_repo: ChatRepo, booking_repo: BookingRepo) -> APIRouter:
    router = APIRouter(tags=["chat"])

    def _require_booking_party(booking_id: str, caller: str):
        booking = booking_repo.get_by_id(booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Booking not found.")
        require_party(caller, booking.buyer_id, booking.seller_id, what="conversation")
        return booking

    @router.get("/api/v1/chat/{booking_id}")
    def get_messages(booking_id: str, caller: str = Depends(current_user)):
        _require_booking_party(booking_id, caller)
        messages = chat_repo.get_messages(booking_id)
        return {"booking_id": booking_id, "messages": [_message_response(m) for m in messages]}

    @router.post("/api/v1/chat/{booking_id}/messages", status_code=201)
    def send_message(booking_id: str, body: SendMessageBody, caller: str = Depends(current_user)):
        require_owner(caller, body.sender_id, "message")
        _require_booking_party(booking_id, caller)
        message = chat_repo.add_message(
            booking_id=booking_id,
            sender_id=body.sender_id,
            text=body.text,
        )
        return _message_response(message)

    return router
