"""
FastAPI router for in-app chat.

Endpoints
---------
GET  /api/v1/chat/{booking_id}                   — list messages for a booking
POST /api/v1/chat/{booking_id}/messages           — send a message
"""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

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

def build_chat_router(chat_repo: ChatRepo) -> APIRouter:
    router = APIRouter(tags=["chat"])

    @router.get("/api/v1/chat/{booking_id}")
    def get_messages(booking_id: str):
        messages = chat_repo.get_messages(booking_id)
        return {"booking_id": booking_id, "messages": [_message_response(m) for m in messages]}

    @router.post("/api/v1/chat/{booking_id}/messages", status_code=201)
    def send_message(booking_id: str, body: SendMessageBody):
        message = chat_repo.add_message(
            booking_id=booking_id,
            sender_id=body.sender_id,
            text=body.text,
        )
        return _message_response(message)

    return router
