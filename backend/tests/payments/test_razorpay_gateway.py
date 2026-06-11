"""
Unit tests for RazorpayGateway against httpx.MockTransport — no network.
"""
import json

import httpx
import pytest

from skillconnect.payments.payment_gateway import (
    PaymentGatewayError,
    RazorpayGateway,
    verify_webhook_signature,
)

ORDER_ID = "order_TEST123"
PAY_ID = "pay_TEST456"


def make_gateway(handler) -> RazorpayGateway:
    return RazorpayGateway(
        key_id="rzp_test_key",
        key_secret="rzp_test_secret",
        transport=httpx.MockTransport(handler),
    )


# ── initiate ───────────────────────────────────────────────────────────────────

def test_initiate_creates_order_and_returns_order_id_as_gateway_ref():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path.endswith("/orders")
        captured.update(json.loads(request.content))
        return httpx.Response(200, json={"id": ORDER_ID, "status": "created"})

    gw = make_gateway(handler)
    result = gw.initiate(amount_paise=100000, method="upi", booking_id="booking-101")

    assert result == {"gateway_ref": ORDER_ID, "status": "initiated"}
    assert captured["amount"] == 100000
    assert captured["currency"] == "INR"
    assert captured["receipt"] == "booking-101"


def test_initiate_raises_gateway_error_on_http_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": {"description": "bad key"}})

    gw = make_gateway(handler)
    with pytest.raises(PaymentGatewayError):
        gw.initiate(amount_paise=100000, method="upi", booking_id="booking-101")


def test_initiate_raises_gateway_error_on_network_failure():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    gw = make_gateway(handler)
    with pytest.raises(PaymentGatewayError):
        gw.initiate(amount_paise=100000, method="upi", booking_id="booking-101")


# ── confirm ────────────────────────────────────────────────────────────────────

def test_confirm_true_when_order_has_captured_payment():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith(f"/orders/{ORDER_ID}/payments")
        return httpx.Response(
            200, json={"items": [{"id": PAY_ID, "status": "captured"}]}
        )

    assert make_gateway(handler).confirm(ORDER_ID) is True


def test_confirm_false_when_no_captured_payment():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"items": [{"id": PAY_ID, "status": "failed"}]}
        )

    assert make_gateway(handler).confirm(ORDER_ID) is False


# ── refund ─────────────────────────────────────────────────────────────────────

def test_refund_posts_refund_against_captured_payment():
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        if request.url.path.endswith(f"/orders/{ORDER_ID}/payments"):
            return httpx.Response(
                200, json={"items": [{"id": PAY_ID, "status": "captured"}]}
            )
        if request.url.path.endswith(f"/payments/{PAY_ID}/refund"):
            return httpx.Response(200, json={"id": "rfnd_TEST789", "status": "processed"})
        return httpx.Response(404)

    assert make_gateway(handler).refund(ORDER_ID) is True
    assert ("POST", f"/v1/payments/{PAY_ID}/refund") in calls


def test_refund_false_when_nothing_captured():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"items": []})

    assert make_gateway(handler).refund(ORDER_ID) is False


# ── webhook signature ──────────────────────────────────────────────────────────

def test_webhook_signature_roundtrip():
    import hashlib
    import hmac as hmac_mod

    secret = "whsec_test"
    body = b'{"event": "payment.captured"}'
    good = hmac_mod.new(secret.encode(), body, hashlib.sha256).hexdigest()

    assert verify_webhook_signature(body, good, secret) is True
    assert verify_webhook_signature(body, "deadbeef", secret) is False
    assert verify_webhook_signature(body, "", secret) is False
    assert verify_webhook_signature(body, good, "") is False
