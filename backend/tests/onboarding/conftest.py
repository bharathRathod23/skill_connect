"""
Shared pytest fixtures for onboarding tests.
Flyway/DB fixtures are stubs — in-memory repos are used for all onboarding tests.
"""
import pytest


@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    """No-op override: onboarding tests are fully in-memory."""
    yield


@pytest.fixture(scope="session")
def db_migrated():
    """No-op: no real DB in sandbox."""
    yield


@pytest.fixture
def db_connection(db_migrated):
    """No-op: schema tests require a real DB; skipped in sandbox."""
    pytest.skip("Requires live PostgreSQL + Flyway")
