"""
Postgres-backed UserRepo implementation (users table, migration V1 + V9).
"""
from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.onboarding.user_repo import User, UserRepo

_COLUMNS = "id, mobile_e164, email, role, auth_method"


def _row_to_user(row) -> User:
    return User(
        id=str(row.id),
        mobile_e164=row.mobile_e164,
        auth_method=row.auth_method,
        role=row.role,
        email=row.email,
    )


class PostgresUserRepo(UserRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def get_by_phone(self, phone: str) -> User | None:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_COLUMNS} FROM users WHERE mobile_e164 = :phone"),
                {"phone": phone},
            ).one_or_none()
        return _row_to_user(row) if row else None

    def get_by_id(self, user_id: str) -> User | None:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_COLUMNS} FROM users WHERE id = CAST(:id AS uuid)"),
                {"id": user_id},
            ).one_or_none()
        return _row_to_user(row) if row else None

    def create(self, phone: str, role: str | None = None) -> User:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO users (mobile_e164, role, auth_method) "
                    "VALUES (:phone, CAST(:role AS user_role), 'mobile_otp') "
                    f"RETURNING {_COLUMNS}"
                ),
                {"phone": phone, "role": role},
            ).one()
        return _row_to_user(row)

    def update_role(self, user_id: str, role: str) -> User | None:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE users SET role = CAST(:role AS user_role), updated_at = NOW() "
                    "WHERE id = CAST(:id AS uuid) "
                    f"RETURNING {_COLUMNS}"
                ),
                {"id": user_id, "role": role},
            ).one_or_none()
        return _row_to_user(row) if row else None
