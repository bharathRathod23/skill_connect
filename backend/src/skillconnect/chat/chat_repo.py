"""
Chat repository abstraction + in-memory implementation.
"""
from __future__ import annotations

import re
import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from skillconnect.chat.models import Message

# Regex: +91 followed by 10 digits, or standalone 10-digit numbers starting with 6-9
_PHONE_RE = re.compile(r'(\+91[\s\-]?\d{10}|\b[6-9]\d{9}\b)')


def _mask_phones(text: str) -> str:
    return _PHONE_RE.sub("[PHONE MASKED]", text)


class ChatRepo(ABC):
    @abstractmethod
    def add_message(
        self,
        booking_id: str,
        sender_id: str,
        text: str,
        is_system: bool = False,
    ) -> Message: ...

    @abstractmethod
    def get_messages(self, booking_id: str) -> list[Message]: ...


class InMemoryChatRepo(ChatRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        # booking_id -> list[Message]
        self._messages: dict[str, list[Message]] = {}

    def add_message(
        self,
        booking_id: str,
        sender_id: str,
        text: str,
        is_system: bool = False,
    ) -> Message:
        safe_text = _mask_phones(text)
        message = Message(
            id=str(uuid.uuid4()),
            booking_id=booking_id,
            sender_id=sender_id,
            text=safe_text,
            sent_at=datetime.now(timezone.utc).isoformat(),
            is_system=is_system,
        )
        self._messages.setdefault(booking_id, []).append(message)
        return message

    def get_messages(self, booking_id: str) -> list[Message]:
        return list(self._messages.get(booking_id, []))
