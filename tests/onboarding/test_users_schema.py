"""
Tests for T1.1: users table schema and forward/reverse migration.

Evidence gate: pytest tests/onboarding/test_users_schema.py green.
"""

import pathlib

import pytest

MIGRATIONS_DIR = pathlib.Path(__file__).parent.parent.parent / "migrations"
FORWARD_SQL = MIGRATIONS_DIR / "V1__init_users.sql"
REVERSE_SQL = MIGRATIONS_DIR / "U1__init_users.sql"


# ---------------------------------------------------------------------------
# File-existence checks (fail fast at collection time if files are missing)
# ---------------------------------------------------------------------------


def test_forward_migration_file_exists():
    assert FORWARD_SQL.exists(), f"Forward migration not found: {FORWARD_SQL}"


def test_reverse_migration_file_exists():
    assert REVERSE_SQL.exists(), f"Undo migration not found: {REVERSE_SQL}"


# ---------------------------------------------------------------------------
# Schema-correctness checks (require live DB via db_conn fixture)
# ---------------------------------------------------------------------------


def _apply_forward(cur):
    cur.execute(FORWARD_SQL.read_text())


def _apply_reverse(cur):
    cur.execute(REVERSE_SQL.read_text())


def _columns(cur):
    cur.execute(
        """
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'users'
        ORDER BY ordinal_position
        """
    )
    return {row[0]: {"type": row[1], "nullable": row[2], "default": row[3]}
            for row in cur.fetchall()}


def test_forward_migration_creates_users_table(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cols = _columns(cur)
    assert cols, "users table not found after forward migration"

    expected_columns = {
        "id", "mobile_e164", "email", "role", "auth_method",
        "created_at", "updated_at",
    }
    assert expected_columns <= cols.keys(), (
        f"Missing columns: {expected_columns - cols.keys()}"
    )
    cur.close()


def test_id_is_uuid_primary_key(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    # data type
    cols = _columns(cur)
    assert cols["id"]["type"] == "uuid", (
        f"id should be uuid, got {cols['id']['type']}"
    )

    # primary key constraint
    cur.execute(
        """
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        WHERE tc.table_schema = 'public'
          AND tc.table_name = 'users'
          AND tc.constraint_type = 'PRIMARY KEY'
        """
    )
    pk_cols = [r[0] for r in cur.fetchall()]
    assert "id" in pk_cols, "id is not the primary key"
    cur.close()


def test_mobile_e164_is_unique_and_nullable(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cols = _columns(cur)
    assert cols["mobile_e164"]["nullable"] == "YES", (
        "mobile_e164 must be nullable"
    )

    # unique index/constraint on mobile_e164
    cur.execute(
        """
        SELECT COUNT(*)
        FROM pg_indexes
        WHERE schemaname = 'public'
          AND tablename  = 'users'
          AND indexdef LIKE '%mobile_e164%'
        """
    )
    cnt = cur.fetchone()[0]
    assert cnt > 0, "No unique index/constraint found on mobile_e164"
    cur.close()


def test_email_is_nullable(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cols = _columns(cur)
    assert cols["email"]["nullable"] == "YES", "email must be nullable"
    cur.close()


def test_role_enum_contains_seller_and_buyer(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cur.execute(
        """
        SELECT e.enumlabel
        FROM pg_enum e
        JOIN pg_type t ON e.enumtypid = t.oid
        WHERE t.typname = 'user_role'
        ORDER BY e.enumlabel
        """
    )
    values = [r[0] for r in cur.fetchall()]
    assert "seller" in values, "'seller' missing from user_role enum"
    assert "buyer" in values, "'buyer' missing from user_role enum"
    cur.close()


def test_auth_method_enum_exists(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cur.execute(
        """
        SELECT COUNT(*)
        FROM pg_type
        WHERE typname = 'auth_method'
          AND typtype = 'e'
        """
    )
    cnt = cur.fetchone()[0]
    assert cnt == 1, "auth_method enum type not found"
    cur.close()


def test_created_at_and_updated_at_have_defaults(db_conn):
    cur = db_conn.cursor()
    _apply_forward(cur)

    cols = _columns(cur)
    assert cols["created_at"]["default"] is not None, (
        "created_at must have a default"
    )
    assert cols["updated_at"]["default"] is not None, (
        "updated_at must have a default"
    )
    cur.close()


def test_reverse_migration_drops_table_and_types(db_conn):
    cur = db_conn.cursor()

    # forward
    _apply_forward(cur)

    cur.execute("SELECT to_regclass('public.users')")
    assert cur.fetchone()[0] is not None, (
        "users table should exist after forward migration"
    )

    # reverse
    _apply_reverse(cur)

    cur.execute("SELECT to_regclass('public.users')")
    assert cur.fetchone()[0] is None, (
        "users table should be absent after reverse migration"
    )

    cur.execute(
        "SELECT COUNT(*) FROM pg_type WHERE typname IN ('user_role', 'auth_method')"
    )
    remaining = cur.fetchone()[0]
    assert remaining == 0, (
        "Enum types should be dropped by the reverse migration"
    )
    cur.close()
