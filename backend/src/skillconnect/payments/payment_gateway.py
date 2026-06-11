"""
Payment gateway abstraction, stub implementation, and Razorpay adapter.
"""
from __future__ import annotations

import hashlib
import hmac
import uuid
from abc import ABC, abstractmethod

import httpx


class PaymentGatewayError(Exception):
    """Raised when the upstream payment gateway rejects or fails a call."""


class PaymentGateway(ABC):
    @abstractmethod
    def initiate(self, amount_paise: int, method: str, booking_id: str) -> dict: ...

    @abstractmethod
    def confirm(self, gateway_ref: str) -> bool: ...

    @abstractmethod
    def refund(self, gateway_ref: str) -> bool: ...


class StubPaymentGateway(PaymentGateway):
    """Stub gateway that always succeeds — for sandbox and tests."""

    def __init__(self) -> None:
        self._initiated_refs: set[str] = set()

    def initiate(self, amount_paise: int, method: str, booking_id: str) -> dict:
        gateway_ref = f"STUB-{uuid.uuid4()}"
        self._initiated_refs.add(gateway_ref)
        return {"gateway_ref": gateway_ref, "status": "initiated"}

    def confirm(self, gateway_ref: str) -> bool:
        return gateway_ref in self._initiated_refs

    def refund(self, gateway_ref: str) -> bool:
        return gateway_ref in self._initiated_refs


class RazorpayGateway(PaymentGateway):
    """
    Razorpay Orders-API adapter.

    ``gateway_ref`` is the Razorpay *order id* (``order_…``). The buyer-side
    checkout completes the payment against that order; capture confirmation
    arrives either via ``confirm()`` polling or the ``payment.captured``
    webhook.

    The HTTP transport is injectable so tests can run against
    ``httpx.MockTransport`` — no network, no credentials.
    """

    def __init__(
        self,
        key_id: str,
        key_secret: str,
        base_url: str = "https://api.razorpay.com/v1",
        transport: httpx.BaseTransport | None = None,
        timeout: float = 5.0,
    ) -> None:
        if not key_id or not key_secret:
            raise ValueError("RazorpayGateway requires key_id and key_secret.")
        self._client = httpx.Client(
            base_url=base_url,
            auth=(key_id, key_secret),
            timeout=timeout,
            transport=transport,
        )

    # ── PaymentGateway interface ───────────────────────────────────────────

    def initiate(self, amount_paise: int, method: str, booking_id: str) -> dict:
        """Create a Razorpay Order; ``receipt=booking_id`` gives gateway-side
        idempotency evidence (one order per booking)."""
        resp = self._post(
            "/orders",
            json={
                "amount": amount_paise,
                "currency": "INR",
                "receipt": booking_id,
                "notes": {"booking_id": booking_id, "method": method},
            },
        )
        order = self._json_or_error(resp, "order create")
        return {"gateway_ref": order["id"], "status": "initiated"}

    def confirm(self, gateway_ref: str) -> bool:
        """True iff the order has at least one *captured* payment."""
        resp = self._get(f"/orders/{gateway_ref}/payments")
        payload = self._json_or_error(resp, "order payments fetch")
        return any(p.get("status") == "captured" for p in payload.get("items", []))

    def refund(self, gateway_ref: str) -> bool:
        """Refund the captured payment attached to the order (normal speed)."""
        resp = self._get(f"/orders/{gateway_ref}/payments")
        payload = self._json_or_error(resp, "order payments fetch")
        captured = [p for p in payload.get("items", []) if p.get("status") == "captured"]
        if not captured:
            return False
        refund_resp = self._post(
            f"/payments/{captured[0]['id']}/refund",
            json={"speed": "normal"},
        )
        self._json_or_error(refund_resp, "refund create")
        return True

    # ── internals ──────────────────────────────────────────────────────────

    def _post(self, path: str, json: dict) -> httpx.Response:
        try:
            return self._client.post(path, json=json)
        except httpx.HTTPError as exc:
            raise PaymentGatewayError(f"Razorpay request failed: {exc}") from exc

    def _get(self, path: str) -> httpx.Response:
        try:
            return self._client.get(path)
        except httpx.HTTPError as exc:
            raise PaymentGatewayError(f"Razorpay request failed: {exc}") from exc

    @staticmethod
    def _json_or_error(resp: httpx.Response, action: str) -> dict:
        if resp.status_code >= 400:
            raise PaymentGatewayError(
                f"Razorpay {action} returned HTTP {resp.status_code}: {resp.text[:200]}"
            )
        return resp.json()


def verify_webhook_signature(body: bytes, signature: str, secret: str) -> bool:
    """
    Verify Razorpay's ``X-Razorpay-Signature`` header: HMAC-SHA256 of the raw
    request body keyed with the webhook secret, constant-time compared.
    """
    if not signature or not secret:
        return False
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
