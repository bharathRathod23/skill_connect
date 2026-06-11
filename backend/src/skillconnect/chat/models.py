"""
Chat domain models.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Message:
    id: str
    booking_id: str
    sender_id: str
    text: str            # phone numbers/emails stripped/masked before storage
    sent_at: str         # ISO datetime
    is_system: bool = False  # True for automated reminders/summaries
