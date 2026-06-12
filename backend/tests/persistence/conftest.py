"""
Fixtures for Postgres-backed repository contract tests.

Runs against the dockerized test DB (localhost:5433). The root conftest's
session fixture flyway-cleans that DB; this package migrates it to head
once, then truncates between tests for isolation.
"""
import subprocess

import pytest
from sqlalchemy import text

from skillconnect.db import create_db_engine

TEST_DB_URL = "postgresql://skillconnect:skillconnect@localhost:5433/skillconnect_test"

_FLYWAY_TEST_ARGS = [
    "-url=jdbc:postgresql://localhost:5433/skillconnect_test",
    "-user=skillconnect",
    "-password=skillconnect",
    "-locations=filesystem:./migrations",
    "-cleanDisabled=false",
]


@pytest.fixture(scope="package")
def pg_engine():
    """Migrate the test DB to head once for this package, return an engine.

    Cleans again on teardown: the schema tests in tests/onboarding apply
    migration SQL directly and assume an empty DB at session start, so this
    package must leave the test DB the way it found it.
    """
    subprocess.run(["flyway", *_FLYWAY_TEST_ARGS, "clean"], check=True, capture_output=True)
    subprocess.run(["flyway", *_FLYWAY_TEST_ARGS, "migrate"], check=True, capture_output=True)
    engine = create_db_engine(TEST_DB_URL)
    yield engine
    engine.dispose()
    subprocess.run(["flyway", *_FLYWAY_TEST_ARGS, "clean"], check=True, capture_output=True)


_ALL_TABLES = (
    "users, listings, listing_photos, bookings, availability_slots, "
    "availability_blocked_dates, payments, gst_invoices, messages, reviews, "
    "reports, strikes, disputes, subscriptions, otp_codes, otp_requests"
)


@pytest.fixture
def clean_tables(pg_engine):
    """Truncate mutable tables before each test for isolation."""
    with pg_engine.begin() as conn:
        conn.execute(text(f"TRUNCATE TABLE {_ALL_TABLES} CASCADE"))
    yield pg_engine
