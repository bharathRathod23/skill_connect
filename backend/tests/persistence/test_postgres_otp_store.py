"""
Contract tests for PostgresOTPStore — the production OTP path.
"""
from sqlalchemy import text

from skillconnect.onboarding.postgres_otp_store import MAX_VERIFY_ATTEMPTS, PostgresOTPStore
from skillconnect.onboarding.sms import SANDBOX_OTP

PHONE = "+919876543210"


def make_store(engine, sandbox=False):
    return PostgresOTPStore(engine, sandbox=sandbox)


def test_production_otp_is_random_not_sandbox(clean_tables):
    store = make_store(clean_tables)
    otps = {store.generate_and_store(f"+9198765432{i:02d}") for i in range(5)}
    assert SANDBOX_OTP not in otps or len(otps) > 1  # random, not the fixed code
    assert all(len(o) == 6 and o.isdigit() for o in otps)


def test_sandbox_mode_keeps_fixed_code(clean_tables):
    store = make_store(clean_tables, sandbox=True)
    assert store.generate_and_store(PHONE) == SANDBOX_OTP


def test_only_hash_stored_at_rest(clean_tables):
    store = make_store(clean_tables)
    otp = store.generate_and_store(PHONE)
    with clean_tables.begin() as conn:
        stored = conn.execute(
            text("SELECT code_hash FROM otp_codes WHERE phone = :p"), {"p": PHONE}
        ).scalar_one()
    assert otp not in stored
    assert len(stored) == 64  # sha256 hex


def test_verify_roundtrip_and_one_time_use(clean_tables):
    store = make_store(clean_tables)
    otp = store.generate_and_store(PHONE)
    assert store.verify(PHONE, "000000") is False or otp == "000000"
    assert store.verify(PHONE, otp) is True
    assert store.verify(PHONE, otp) is False  # consumed


def test_expired_code_rejected(clean_tables):
    store = make_store(clean_tables)
    otp = store.generate_and_store(PHONE)
    with clean_tables.begin() as conn:
        conn.execute(
            text("UPDATE otp_codes SET expires_at = NOW() - interval '1 minute' WHERE phone = :p"),
            {"p": PHONE},
        )
    assert store.verify(PHONE, otp) is False


def test_brute_force_attempts_capped(clean_tables):
    store = make_store(clean_tables)
    otp = store.generate_and_store(PHONE)
    for _ in range(MAX_VERIFY_ATTEMPTS):
        assert store.verify(PHONE, "999999") is False or otp == "999999"
    # even the CORRECT code is dead after the attempt cap
    assert store.verify(PHONE, otp) is False


def test_rate_limit_survives_store_instances(clean_tables):
    store = make_store(clean_tables)
    for _ in range(5):
        assert store.is_rate_limited(PHONE) is False
        store.generate_and_store(PHONE)
    # a FRESH instance (e.g. another server process) still sees the limit
    fresh = make_store(clean_tables)
    assert fresh.is_rate_limited(PHONE) is True
