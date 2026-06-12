"""
Unit tests for the production SMS adapters (MSG91, Twilio) against
httpx.MockTransport — no network, no credentials.
"""
import httpx
import pytest

from skillconnect.onboarding.sms import (
    MSG91SMSGateway,
    SMSDeliveryError,
    TwilioSMSGateway,
)


# ── MSG91 ──────────────────────────────────────────────────────────────────────

def test_msg91_sends_otp_with_template_and_mobile():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured["params"] = dict(request.url.params)
        captured["authkey"] = request.headers.get("authkey")
        return httpx.Response(200, json={"type": "success", "request_id": "r1"})

    gw = MSG91SMSGateway("test-key", "tmpl-1", transport=httpx.MockTransport(handler))
    gw.send_otp("+919876543210", "123456")

    assert captured["path"] == "/api/v5/otp"
    assert captured["params"]["mobile"] == "919876543210"  # no leading +
    assert captured["params"]["otp"] == "123456"
    assert captured["params"]["template_id"] == "tmpl-1"
    assert captured["authkey"] == "test-key"


def test_msg91_error_raises_delivery_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"type": "error", "message": "invalid template"})

    gw = MSG91SMSGateway("k", "t", transport=httpx.MockTransport(handler))
    with pytest.raises(SMSDeliveryError):
        gw.send_otp("+919876543210", "123456")


def test_msg91_requires_credentials():
    with pytest.raises(ValueError):
        MSG91SMSGateway("", "")


# ── Twilio ─────────────────────────────────────────────────────────────────────

def test_twilio_sends_message_with_otp_body():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured["body"] = request.content.decode()
        return httpx.Response(201, json={"sid": "SM123", "status": "queued"})

    gw = TwilioSMSGateway("AC123", "token", "+15550006789",
                          transport=httpx.MockTransport(handler))
    gw.send_otp("+919876543210", "123456")

    assert captured["path"] == "/2010-04-01/Accounts/AC123/Messages.json"
    assert "123456" in captured["body"]
    assert "%2B919876543210" in captured["body"]  # urlencoded To


def test_twilio_http_error_raises_delivery_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"message": "auth error"})

    gw = TwilioSMSGateway("AC1", "bad", "+15550006789",
                          transport=httpx.MockTransport(handler))
    with pytest.raises(SMSDeliveryError):
        gw.send_otp("+919876543210", "123456")
