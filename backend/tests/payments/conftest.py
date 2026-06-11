"""
Payment tests are fully in-memory — no real DB or Flyway needed.
"""
import pytest


@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    """No-op override of the session-scoped DB fixture."""
    yield
