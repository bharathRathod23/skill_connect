"""
Override the session-scoped autouse DB fixture for listing tests.
Listing tests use InMemoryListingRepo — no real DB or Flyway needed.
"""
import pytest


@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    """No-op override: listing tests are fully in-memory."""
    yield
