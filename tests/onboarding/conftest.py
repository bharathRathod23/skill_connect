"""
Shared pytest fixtures for onboarding tests.
"""
import subprocess
import os
import pytest

# ── Database connection settings for the test DB ──────────────────────────────
TEST_DB_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://skillconnect:skillconnect@localhost:5433/skillconnect_test",
)

FLYWAY_TEST_CONF = {
    "flyway.url": "jdbc:postgresql://localhost:5433/skillconnect_test",
    "flyway.user": "skillconnect",
    "flyway.password": "skillconnect",
    "flyway.locations": "filesystem:./migrations",
}


def _flyway(*args) -> subprocess.CompletedProcess:
    """Run a Flyway CLI command against the test database."""
    conf_args = [f"-{k}={v}" for k, v in FLYWAY_TEST_CONF.items()]
    result = subprocess.run(
        ["flyway", *conf_args, *args],
        capture_output=True,
        text=True,
    )
    return result


@pytest.fixture(scope="session")
def db_migrated():
    """
    Session-scoped fixture: runs flyway migrate before the test session
    and flyway undo (clean) after.
    """
    migrate_result = _flyway("migrate")
    assert migrate_result.returncode == 0, (
        f"flyway migrate failed:\n{migrate_result.stdout}\n{migrate_result.stderr}"
    )
    yield
    # Tear down: clean all objects so the next run starts fresh
    _flyway("clean")


@pytest.fixture
def db_connection(db_migrated):
    """
    Per-test psycopg2 connection against the test database.
    Rolls back after each test so tests remain isolated.
    """
    import psycopg2

    conn = psycopg2.connect(TEST_DB_URL)
    conn.autocommit = False
    yield conn
    conn.rollback()
    conn.close()
