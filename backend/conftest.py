import os
import subprocess
import psycopg2
import pytest

# Tests must never pick up a real DATABASE_URL from the environment or
# backend/.env — create_app() in unit tests stays in-memory; the Postgres
# contract tests in tests/persistence/ wire their engine explicitly.
os.environ["SKILLCONNECT_DATABASE_URL"] = ""

DB_DSN = os.environ.get(
    "SKILLCONNECT_TEST_DB_DSN",
    "dbname=skillconnect_test host=localhost port=5433 user=skillconnect password=skillconnect",
)

_FLYWAY_TEST_ARGS = [
    "-url=jdbc:postgresql://localhost:5433/skillconnect_test",
    "-user=skillconnect",
    "-password=skillconnect",
    "-locations=filesystem:./migrations",
    "-cleanDisabled=false",
]


@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    """
    Session-scoped autouse fixture.
    Wipes the test DB schema at the start of every pytest session so
    schema tests (which apply migration SQL directly) always start clean.
    """
    subprocess.run(["flyway", *_FLYWAY_TEST_ARGS, "clean"], check=True)
    yield


@pytest.fixture(scope="function")
def db_conn(clean_test_db):
    """Transactional DB connection; rolls back all DDL at end of each test."""
    conn = psycopg2.connect(DB_DSN)
    conn.autocommit = False
    yield conn
    conn.rollback()
    conn.close()
