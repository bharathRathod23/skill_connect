"""
Tests for T1.3: Role selection + toggle endpoint.

Evidence gate:
    pytest tests/onboarding/test_role_selection.py

Covers AC-004 — role persists at sign-up and is togglable via PATCH.
"""
import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app
from skillconnect.onboarding.sms import FakeSMSGateway
from skillconnect.onboarding.otp_store import InMemoryOTPStore
from skillconnect.onboarding.user_repo import InMemoryUserRepo


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def fake_sms():
    return FakeSMSGateway()


@pytest.fixture
def otp_store():
    return InMemoryOTPStore()


@pytest.fixture
def user_repo():
    return InMemoryUserRepo()


@pytest.fixture
def client(fake_sms, otp_store, user_repo):
    app = create_app(sms_gateway=fake_sms, otp_store=otp_store, user_repo=user_repo)
    return TestClient(app)


@pytest.fixture
def registered_seller(client, fake_sms):
    """Register a seller via OTP flow; return user_id."""
    phone = "+919876543210"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": fake_sms.last_otp, "role": "seller"},
    )
    assert resp.status_code == 201
    return resp.json()["user_id"]


@pytest.fixture
def registered_buyer(client, fake_sms):
    """Register a buyer via OTP flow; return user_id."""
    phone = "+919988776655"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": fake_sms.last_otp, "role": "buyer"},
    )
    assert resp.status_code == 201
    return resp.json()["user_id"]


# ---------------------------------------------------------------------------
# GET /api/v1/users/{userId} — role round-trips
# ---------------------------------------------------------------------------


def test_get_user_returns_seller_role(client, registered_seller):
    """AC-004: role set at sign-up is returned by the profile API."""
    user_id = registered_seller
    resp = client.get(f"/api/v1/users/{user_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "seller"


def test_get_user_returns_buyer_role(client, registered_buyer):
    """AC-004: buyer role persists through GET."""
    user_id = registered_buyer
    resp = client.get(f"/api/v1/users/{user_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "buyer"


def test_get_user_not_found(client):
    """GET for unknown userId returns 404."""
    resp = client.get("/api/v1/users/nonexistent-id-abc123")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# PATCH /api/v1/users/{userId}/role — toggle
# ---------------------------------------------------------------------------


def test_patch_role_seller_to_buyer(client, registered_seller):
    """AC-004: PATCH flips seller → buyer and response reflects new role."""
    user_id = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "buyer"


def test_patch_role_buyer_to_seller(client, registered_buyer):
    """AC-004: PATCH flips buyer → seller and response reflects new role."""
    user_id = registered_buyer
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "seller"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "seller"


def test_patch_role_persists_on_get(client, registered_seller):
    """AC-004: after PATCH, GET returns the updated role."""
    user_id = registered_seller
    # Flip to buyer
    client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"})
    # GET must now show buyer
    resp = client.get(f"/api/v1/users/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["role"] == "buyer"


def test_patch_role_surfaces_alternate_schema(client, registered_seller):
    """AC-004: response surfaces alternate profile_type after flip."""
    user_id = registered_seller
    # Before patch: seller profile_type
    resp = client.get(f"/api/v1/users/{user_id}")
    assert resp.json()["profile_type"] == "seller"

    # After patch: buyer profile_type
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"})
    assert resp.status_code == 200
    assert resp.json()["profile_type"] == "buyer"


def test_patch_role_invalid_value_rejected(client, registered_seller):
    """PATCH with a role value other than seller/buyer returns 422."""
    user_id = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "admin"})
    assert resp.status_code == 422


def test_patch_role_missing_body_rejected(client, registered_seller):
    """PATCH with no body returns 422."""
    user_id = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={})
    assert resp.status_code == 422


def test_patch_role_user_not_found(client):
    """PATCH for unknown userId returns 404."""
    resp = client.patch(
        "/api/v1/users/nonexistent-id-abc123/role", json={"role": "buyer"}
    )
    assert resp.status_code == 404
