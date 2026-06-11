"""
Database configuration and engine factory.

Settings are read from the environment (and backend/.env if present):

    SKILLCONNECT_DATABASE_URL=postgresql://user:pass@host:port/dbname

When SKILLCONNECT_DATABASE_URL is set, ``create_app()`` wires the
Postgres-backed repositories; when unset, the in-memory repositories are
used (sandbox + tests). Pointing at Supabase later is the same URL with
Supabase's session-pooler connection string — no code change.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


class Settings(BaseSettings):
    """Environment-driven app settings (prefix: SKILLCONNECT_)."""

    database_url: str | None = None
    jwt_secret: str | None = None
    jwt_ttl_minutes: int = 1440  # 24h sessions
    admin_api_key: str | None = None

    model_config = SettingsConfigDict(
        env_prefix="SKILLCONNECT_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


def get_settings() -> Settings:
    return Settings()


def create_db_engine(database_url: str) -> Engine:
    """Engine with pre-ping (drops dead pooled connections — important for
    cloud Postgres like Supabase, whose poolers reap idle sessions)."""
    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
    )
