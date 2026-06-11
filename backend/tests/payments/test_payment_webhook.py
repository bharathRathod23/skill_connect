"""
API tests for the Razorpay webhook endpoint and initiate-idempotency.

Covers PRD payments-escrow constraints:
- webhook signature verification is mandatory (401 on bad signature),
- escrow capture via payment.captured,
- idempotent event replay (no double transitions),
- one live payment per booking (no double-charge on re-initiate).
"""
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app

WEBHOOK_SECRET = "whsec_test_secret"
WEBHOOK_URL = "/api/v1/payments/webhook"

INITIATE_BODY = {
    "booking_id": "booking-101",
    "buyer_id": "buyer-001",
    "seller_id": "seller-001",
    "amount_paise": 100000,
    "method": "upi",
}


@pytest.fixture
def client():
    return TestClient(create_app(payment_webhook_secret=WEBHOOK_SECRET))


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


def initiate(client) -> dict:
    r = client.post("/api/v1/payments/initiate", json=INITIATE_BODY)
    assert r.status_code == 201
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

def test_payment_captured_moves_payment_to_escrow_and_invoices(client):
    payment = initiate(client)
    r = post_event(client, "payment.captured", payment["gateway_ref"])
    assert r.status_code == 200
    assert r.json()["status"] == "processed"

    fetched = client.get(f"/api/v1/payments/{payment['payment_id']}").json()
    assert fetched["status"] == "held_in_escrow"
    assert fetched["gst_invoice_number"] != ""


def test_payment_captured_replay_is_idempotent(client):
    payment = initiate(client)
    first = post_event(client, "payment.captured", payment["gateway_ref"])
    invoice_after_first = client.get(
        f"/api/v1/payments/{payment['payment_id']}"
    ).json()["gst_invoice_number"]

    replay = post_event(client, "payment.captured", payment["gateway_ref"])
    assert first.status_code == replay.status_code == 200
    assert replay.json()["status"] == "ok"

    fetched = client.get(f"/api/v1/payments/{payment['payment_id']}").json()
    assert fetched["status"] == "held_in_escrow"
    assert fetched["gst_invoice_number"] == invoice_after_first


# ── payment.failed / refund.processed ──────────────────────────────────────────

def test_payment_failed_marks_payment_failed(client):
    payment = initiate(client)
    r = post_event(client, "payment.failed", payment["gateway_ref"])
    assert r.status_code == 200

    fetched = client.get(f"/api/v1/payments/{payment['payment_id']}").json()
    assert fetched["status"] == "failed"


def test_refund_processed_marks_payment_refunded(client):
    payment = initiate(client)
    post_event(client, "payment.captured", payment["gateway_ref"])

    r = post_event(client, "refund.processed", payment["gateway_ref"])
    assert r.status_code == 200

    fetched = client.get(f"/api/v1/payments/{payment['payment_id']}").json()
    assert fetched["status"] == "refunded"
    assert fetched["refund_status"] == "processed"


def test_unknown_order_and_unhandled_event_are_ignored(client):
    r = post_event(client, "payment.captured", "order_UNKNOWN")
    assert r.status_code == 200
    assert r.json()["status"] == "ignored"

    payment = initiate(client)
    r = post_event(client, "order.paid", payment["gateway_ref"])
    assert r.status_code == 200
    assert r.json()["status"] == "ignored"


# ── initiate idempotency ───────────────────────────────────────────────────────

def test_reinitiate_same_booking_returns_existing_payment(client):
    first = initiate(client)
    r = client.post("/api/v1/payments/initiate", json=INITIATE_BODY)
    assert r.status_code == 200  # not 201 — nothing new was created
    assert r.json()["payment_id"] == first["payment_id"]


def test_reinitiate_allowed_after_failed_payment(client):
    first = initiate(client)
    post_event(client, "payment.failed", first["gateway_ref"])

    r = client.post("/api/v1/payments/initiate", json=INITIATE_BODY)
    assert r.status_code == 201
    assert r.json()["payment_id"] != first["payment_id"]
