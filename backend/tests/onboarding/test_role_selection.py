"""
Tests for T1.3: Role selection + toggle endpoint (under session-token auth).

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

from tests.api_helpers import onboard


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def client():
    app = create_app(
        sms_gateway=FakeSMSGateway(),
        otp_store=InMemoryOTPStore(),
        user_repo=InMemoryUserRepo(),
    )
    return TestClient(app)


@pytest.fixture
def registered_seller(client):
    """Register a seller via OTP flow; return (user_id, auth headers)."""
    return onboard(client, "+919876543210", "seller")


@pytest.fixture
def registered_buyer(client):
    """Register a buyer via OTP flow; return (user_id, auth headers)."""
    return onboard(client, "+919988776655", "buyer")


# ---------------------------------------------------------------------------
# GET /api/v1/users/{userId} — role round-trips
# ---------------------------------------------------------------------------


def test_get_user_returns_seller_role(client, registered_seller):
    """AC-004: role set at sign-up is returned by the profile API."""
    user_id, headers = registered_seller
    resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "seller"


def test_get_user_returns_buyer_role(client, registered_buyer):
    """AC-004: buyer role persists through GET."""
    user_id, headers = registered_buyer
    resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "buyer"


def test_get_user_requires_auth(client, registered_seller):
    user_id, _ = registered_seller
    assert client.get(f"/api/v1/users/{user_id}").status_code == 401


def test_get_other_user_forbidden(client, registered_seller, registered_buyer):
    """Account records are private: one user cannot read another's."""
    seller_id, _ = registered_seller
    _, buyer_headers = registered_buyer
    resp = client.get(f"/api/v1/users/{seller_id}", headers=buyer_headers)
    assert resp.status_code == 403


# ---------------------------------------------------------------------------
# PATCH /api/v1/users/{userId}/role — toggle
# ---------------------------------------------------------------------------


def test_patch_role_seller_to_buyer(client, registered_seller):
    """AC-004: PATCH flips seller → buyer and response reflects new role."""
    user_id, headers = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "buyer"


def test_patch_role_buyer_to_seller(client, registered_buyer):
    """AC-004: PATCH flips buyer → seller and response reflects new role."""
    user_id, headers = registered_buyer
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "seller"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["user_id"] == user_id
    assert data["role"] == "seller"


def test_patch_role_persists_on_get(client, registered_seller):
    """AC-004: after PATCH, GET returns the updated role."""
    user_id, headers = registered_seller
    client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"}, headers=headers)
    resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["role"] == "buyer"


def test_patch_role_surfaces_alternate_schema(client, registered_seller):
    """AC-004: response surfaces alternate profile_type after flip."""
    user_id, headers = registered_seller
    resp = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert resp.json()["profile_type"] == "seller"

    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "buyer"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["profile_type"] == "buyer"


def test_patch_role_invalid_value_rejected(client, registered_seller):
    """PATCH with a role value other than seller/buyer returns 422."""
    user_id, headers = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={"role": "admin"}, headers=headers)
    assert resp.status_code == 422


def test_patch_role_missing_body_rejected(client, registered_seller):
    """PATCH with no body returns 422."""
    user_id, headers = registered_seller
    resp = client.patch(f"/api/v1/users/{user_id}/role", json={}, headers=headers)
    assert resp.status_code == 422


def test_patch_other_user_role_forbidden(client, registered_seller, registered_buyer):
    """One user cannot flip another user's role."""
    seller_id, _ = registered_seller
    _, buyer_headers = registered_buyer
    resp = client.patch(
        f"/api/v1/users/{seller_id}/role", json={"role": "buyer"}, headers=buyer_headers
    )
    assert resp.status_code == 403
