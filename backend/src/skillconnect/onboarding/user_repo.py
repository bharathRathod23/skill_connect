"""
User repository abstraction.

UserRepo — abstract interface.
InMemoryUserRepo — in-memory test double; does not touch PostgreSQL.

The DB-backed implementation (psycopg2 + the V1 migration) will be wired up
in a later task when the endpoint integration tests require a live DB.
"""
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class User:
    id: str
    mobile_e164: str
    auth_method: str = "mobile_otp"
    role: str | None = None
    email: str | None = None


class UserRepo(ABC):
    @abstractmethod
    def get_by_phone(self, phone: str) -> User | None:
        """Return the User for *phone*, or None if not found."""

    @abstractmethod
    def get_by_id(self, user_id: str) -> User | None:
        """Return the User for *user_id*, or None if not found."""

    @abstractmethod
    def create(self, phone: str, role: str | None = None) -> User:
        """Persist a new user and return the hydrated User object."""

    @abstractmethod
    def update_role(self, user_id: str, role: str) -> User | None:
        """Update the role for *user_id*. Returns updated User or None if not found."""


class InMemoryUserRepo(UserRepo):
    """In-memory test double — keyed by mobile_e164 and by id."""

    def __init__(self) -> None:
        self._by_phone: dict[str, User] = {}
        self._by_id: dict[str, User] = {}

    def get_by_phone(self, phone: str) -> User | None:
        return self._by_phone.get(phone)

    def get_by_id(self, user_id: str) -> User | None:
        return self._by_id.get(user_id)

    def create(self, phone: str, role: str | None = None) -> User:
        user = User(
            id=str(uuid.uuid4()),
            mobile_e164=phone,
            auth_method="mobile_otp",
            role=role,
        )
        self._by_phone[phone] = user
        self._by_id[user.id] = user
        return user

    def update_role(self, user_id: str, role: str) -> User | None:
        user = self._by_id.get(user_id)
        if user is None:
            return None
        user.role = role
        return user
