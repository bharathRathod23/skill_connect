"""
API tests for the Razorpay webhook endpoint and initiate-idempotency.

Covers PRD payments-escrow constraints:
- webhook signature verification is mandatory (401 on bad signature),
- escrow capture via payment.captured,
- idempotent event replay (no double transitions),
- one live payment per booking (no double-charge on re-initiate).

The webhook itself authenticates by HMAC signature (machine-to-machine);
buyer-facing endpoints require session tokens.
"""
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app
from skillconnect.onboarding.otp_store import InMemoryOTPStore
from skillconnect.onboarding.sms import FakeSMSGateway

from tests.api_helpers import onboard

WEBHOOK_SECRET = "whsec_test_secret"
WEBHOOK_URL = "/api/v1/payments/webhook"


@pytest.fixture
def client():
    return TestClient(
        create_app(
            sms_gateway=FakeSMSGateway(),
            otp_store=InMemoryOTPStore(),
            payment_webhook_secret=WEBHOOK_SECRET,
        )
    )


@pytest.fixture
def buyer(client):
    return onboard(client, "+919876500501", "buyer")


@pytest.fixture
def seller(client):
    return onboard(client, "+919876500502", "seller")


def sign(body: bytes) -> str:
    return hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()


def post_event(client, event_type: str, order_id: str, signature: str | None = None):
    body = json.dumps(
        {
            "event": event_type,
            "payload": {
                "payment": {
                    "entity": {"id": "pay_TEST456", "order_id": order_id}
                }
            },
        }
    ).encode()
    return client.post(
        WEBHOOK_URL,
        content=body,
        headers={
            "Content-Type": "application/json",
            "X-Razorpay-Signature": signature if signature is not None else sign(body),
        },
    )


def initiate(client, buyer, seller) -> dict:
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post(
        "/api/v1/payments/initiate",
        json={
            "booking_id": "booking-101",
            "buyer_id": buyer_id,
            "seller_id": seller_id,
            "amount_paise": 100000,
            "method": "upi",
        },
        headers=buyer_h,
    )
    assert r.status_code == 201
    return r.json()


def get_payment(client, buyer, payment_id) -> dict:
    _, buyer_h = buyer
    r = client.get(f"/api/v1/payments/{payment_id}", headers=buyer_h)
    assert r.status_code == 200
    return r.json()


# ── signature enforcement ──────────────────────────────────────────────────────

def test_webhook_rejects_invalid_signature(client):
    r = post_event(client, "payment.captured", "order_X", signature="bad-signature")
    assert r.status_code == 401


def test_webhook_rejects_missing_signature(client):
    r = client.post(WEBHOOK_URL, content=b"{}", headers={"Content-Type": "application/json"})
    assert r.status_code == 401


def test_webhook_503_when_secret_not_configured():
    unconfigured = TestClient(create_app(payment_webhook_secret=""))
    r = unconfigured.post(WEBHOOK_URL, content=b"{}")
    assert r.status_code == 503


# ── payment.captured → escrow ──────────────────────────────────────────────────

def test_payment_captured_moves_payment_to_escrow_and_invoices(client, buyer, seller):
    payment = initiate(client, buyer, seller)
    r = post_event(client, "payment.captured", payment["gateway_ref"])
    assert r.status_code == 200
    assert r.json()["status"] == "processed"

    fetched = get_payment(client, buyer, payment["payment_id"])
    assert fetched["status"] == "held_in_escrow"
    assert fetched["gst_invoice_number"] != ""


def test_payment_captured_replay_is_idempotent(client, buyer, seller):
    payment = initiate(client, buyer, seller)
    first = post_event(client, "payment.captured", payment["gateway_ref"])
    invoice_after_first = get_payment(client, buyer, payment["payment_id"])["gst_invoice_number"]

    replay = post_event(client, "payment.captured", payment["gateway_ref"])
    assert first.status_code == replay.status_code == 200
    assert replay.json()["status"] == "ok"

    fetched = get_payment(client, buyer, payment["payment_id"])
    assert fetched["status"] == "held_in_escrow"
    assert fetched["gst_invoice_number"] == invoice_after_first


# ── payment.failed / refund.processed ──────────────────────────────────────────

def test_payment_failed_marks_payment_failed(client, buyer, seller):
    payment = initiate(client, buyer, seller)
    r = post_event(client, "payment.failed", payment["gateway_ref"])
    assert r.status_code == 200
    assert get_payment(client, buyer, payment["payment_id"])["status"] == "failed"


def test_refund_processed_marks_payment_refunded(client, buyer, seller):
    payment = initiate(client, buyer, seller)
    post_event(client, "payment.captured", payment["gateway_ref"])

    r = post_event(client, "refund.processed", payment["gateway_ref"])
    assert r.status_code == 200

    fetched = get_payment(client, buyer, payment["payment_id"])
    assert fetched["status"] == "refunded"
    assert fetched["refund_status"] == "processed"


def test_unknown_order_and_unhandled_event_are_ignored(client, buyer, seller):
    r = post_event(client, "payment.captured", "order_UNKNOWN")
    assert r.status_code == 200
    assert r.json()["status"] == "ignored"

    payment = initiate(client, buyer, seller)
    r = post_event(client, "order.paid", payment["gateway_ref"])
    assert r.status_code == 200
    assert r.json()["status"] == "ignored"


# ── initiate idempotency ───────────────────────────────────────────────────────

def test_reinitiate_same_booking_returns_existing_payment(client, buyer, seller):
    first = initiate(client, buyer, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post(
        "/api/v1/payments/initiate",
        json={
            "booking_id": "booking-101",
            "buyer_id": buyer_id,
            "seller_id": seller_id,
            "amount_paise": 100000,
            "method": "upi",
        },
        headers=buyer_h,
    )
    assert r.status_code == 200  # not 201 — nothing new was created
    assert r.json()["payment_id"] == first["payment_id"]


def test_reinitiate_allowed_after_failed_payment(client, buyer, seller):
    first = initiate(client, buyer, seller)
    post_event(client, "payment.failed", first["gateway_ref"])

    second = initiate(client, buyer, seller)
    assert second["payment_id"] != first["payment_id"]
