import os
import psycopg2
import pytest

DB_DSN = os.environ.get(
    "SKILLCONNECT_TEST_DB_DSN",
    "dbname=skillconnect_test host=localhost",
)


@pytest.fixture(scope="function")
def db_conn():
    """Transactional DB connection; rolls back all DDL at end of each test."""
    conn = psycopg2.connect(DB_DSN)
    conn.autocommit = False
    yield conn
    conn.rollback()
    conn.close()
