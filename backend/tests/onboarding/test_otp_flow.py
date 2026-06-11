"""
Tests for T1.2: SMS OTP issue + verify endpoints.

Evidence gate:
    pytest tests/onboarding/test_otp_flow.py -k "issue or verify or ratelimit"

Covers AC-001 (seller OTP step) and AC-002 (buyer OTP step).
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


# ---------------------------------------------------------------------------
# issue — POST /api/v1/auth/otp/request
# ---------------------------------------------------------------------------


def test_issue_otp_success(client, fake_sms):
    resp = client.post("/api/v1/auth/otp/request", json={"phone": "+919876543210"})
    assert resp.status_code == 200
    assert resp.json()["message"] == "OTP sent"
    assert fake_sms.last_sent_to == "+919876543210"
    assert fake_sms.last_otp is not None


def test_issue_otp_missing_phone(client):
    resp = client.post("/api/v1/auth/otp/request", json={})
    assert resp.status_code == 422


def test_issue_otp_short_number(client):
    resp = client.post("/api/v1/auth/otp/request", json={"phone": "123"})
    assert resp.status_code == 422


def test_issue_otp_non_india_phone(client):
    resp = client.post("/api/v1/auth/otp/request", json={"phone": "+15551234567"})
    assert resp.status_code == 422


def test_issue_otp_landline_prefix_rejected(client):
    # India landline numbers start with digits < 6; should be rejected.
    resp = client.post("/api/v1/auth/otp/request", json={"phone": "+911112345678"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# verify — POST /api/v1/auth/otp/verify
# ---------------------------------------------------------------------------


def test_verify_otp_success_new_seller(client, fake_sms):
    phone = "+919876543210"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    otp = fake_sms.last_otp

    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": otp, "role": "seller"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert "user_id" in data
    assert "session_token" in data
    assert data["role"] == "seller"
    assert data["auth_method"] == "mobile_otp"


def test_verify_otp_existing_user_returns_200(client, fake_sms):
    phone = "+919876543210"
    # First registration
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": fake_sms.last_otp, "role": "seller"},
    )
    # Second login
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": fake_sms.last_otp},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "user_id" in data
    assert "session_token" in data


def test_verify_otp_wrong_code(client):
    phone = "+919876543210"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})

    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": "000000"},
    )
    assert resp.status_code == 401


def test_verify_otp_no_pending_request(client):
    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": "+919999999999", "otp": "123456"},
    )
    assert resp.status_code == 401


def test_verify_otp_missing_fields(client):
    resp = client.post("/api/v1/auth/otp/verify", json={"phone": "+919876543210"})
    assert resp.status_code == 422


def test_verify_ac001_seller_otp(client, fake_sms):
    """AC-001: seller OTP step — phone +91-9876543210."""
    phone = "+919876543210"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    otp = fake_sms.last_otp

    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": otp, "role": "seller"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["role"] == "seller"
    assert data["auth_method"] == "mobile_otp"
    assert "user_id" in data
    assert "session_token" in data


def test_verify_ac002_buyer_otp(client, fake_sms):
    """AC-002: buyer OTP step — phone +91-9988776655, sandbox OTP 654321."""
    phone = "+919988776655"
    client.post("/api/v1/auth/otp/request", json={"phone": phone})
    otp = fake_sms.last_otp
    assert otp == "654321", "FakeSMSGateway must issue the sandbox OTP 654321"

    resp = client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": phone, "otp": otp, "role": "buyer"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["role"] == "buyer"
    assert "user_id" in data
    assert "session_token" in data


# ---------------------------------------------------------------------------
# ratelimit — rate-limiting on POST /api/v1/auth/otp/request
# ---------------------------------------------------------------------------


def test_ratelimit_after_five_requests(client):
    phone = "+919876543210"
    for _ in range(5):
        resp = client.post("/api/v1/auth/otp/request", json={"phone": phone})
        assert resp.status_code == 200

    resp = client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert resp.status_code == 429


def test_ratelimit_per_number_independent(client):
    phone1 = "+919876543210"
    phone2 = "+919988776655"
    for _ in range(5):
        client.post("/api/v1/auth/otp/request", json={"phone": phone1})

    # Different number is not rate-limited.
    resp = client.post("/api/v1/auth/otp/request", json={"phone": phone2})
    assert resp.status_code == 200


def test_ratelimit_response_has_detail(client):
    phone = "+919876543210"
    for _ in range(5):
        client.post("/api/v1/auth/otp/request", json={"phone": phone})

    resp = client.post("/api/v1/auth/otp/request", json={"phone": phone})
    assert resp.status_code == 429
    assert "detail" in resp.json()
