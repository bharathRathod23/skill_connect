"""
Contract tests for PostgresUserRepo against the dockerized test DB —
the same behavioral contract InMemoryUserRepo satisfies, plus durability
(state survives across independent connections/instances).
"""
import pytest

from skillconnect.onboarding.postgres_repo import PostgresUserRepo

PHONE = "+919876543210"


@pytest.fixture
def repo(clean_tables):
    return PostgresUserRepo(clean_tables)


def test_create_returns_hydrated_user(repo):
    user = repo.create(PHONE, role="buyer")
    assert user.id  # uuid assigned by the DB
    assert user.mobile_e164 == PHONE
    assert user.role == "buyer"
    assert user.auth_method == "mobile_otp"


def test_create_without_role_allowed(repo):
    """Onboarding contract: role may be chosen after OTP verification (V9)."""
    user = repo.create(PHONE)
    assert user.role is None


def test_get_by_phone_and_id_roundtrip(repo):
    created = repo.create(PHONE, role="seller")
    assert repo.get_by_phone(PHONE).id == created.id
    assert repo.get_by_id(created.id).mobile_e164 == PHONE


def test_get_misses_return_none(repo):
    assert repo.get_by_phone("+919999999999") is None
    assert repo.get_by_id("00000000-0000-0000-0000-000000000000") is None


def test_update_role_persists(repo):
    user = repo.create(PHONE, role="buyer")
    updated = repo.update_role(user.id, "seller")
    assert updated.role == "seller"
    assert repo.get_by_id(user.id).role == "seller"


def test_update_role_unknown_user_returns_none(repo):
    assert repo.update_role("00000000-0000-0000-0000-000000000000", "seller") is None


def test_duplicate_phone_rejected_by_db(repo):
    repo.create(PHONE, role="buyer")
    with pytest.raises(Exception):  # unique constraint on mobile_e164
        repo.create(PHONE, role="seller")


def test_durability_across_repo_instances(clean_tables):
    """The point of this whole exercise: data outlives the repo object."""
    PostgresUserRepo(clean_tables).create(PHONE, role="buyer")

    fresh_repo = PostgresUserRepo(clean_tables)
    found = fresh_repo.get_by_phone(PHONE)
    assert found is not None
    assert found.role == "buyer"
