"""
Postgres-backed ChatRepo (messages table, V5).
"""
from __future__ import annotations

import uuid

from sqlalchemy import text as sql_text
from sqlalchemy.engine import Engine

from skillconnect.chat.chat_repo import ChatRepo, _mask_phones
from skillconnect.chat.models import Message


def _row_to_message(row) -> Message:
    return Message(
        id=row.id,
        booking_id=row.booking_id,
        sender_id=row.sender_id,
        text=row.text,
        sent_at=row.sent_at.isoformat(),
        is_system=row.is_system,
    )


class PostgresChatRepo(ChatRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def add_message(
        self,
        booking_id: str,
        sender_id: str,
        text: str,
        is_system: bool = False,
    ) -> Message:
        safe_text = _mask_phones(text)
        with self._engine.begin() as conn:
            row = conn.execute(
                sql_text(
                    "INSERT INTO messages (id, booking_id, sender_id, text, is_system) "
                    "VALUES (:id, :booking_id, :sender_id, :text, :is_system) "
                    "RETURNING id, booking_id, sender_id, text, sent_at, is_system"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "booking_id": booking_id,
                    "sender_id": sender_id,
                    "text": safe_text,
                    "is_system": is_system,
                },
            ).one()
        return _row_to_message(row)

    def get_messages(self, booking_id: str) -> list[Message]:
        with self._engine.begin() as conn:
            rows = conn.execute(
                sql_text(
                    "SELECT id, booking_id, sender_id, text, sent_at, is_system "
                    "FROM messages WHERE booking_id = :bid ORDER BY sent_at"
                ),
                {"bid": booking_id},
            ).all()
        return [_row_to_message(r) for r in rows]
