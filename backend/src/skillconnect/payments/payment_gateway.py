"""
Payment gateway abstraction and stub implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod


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
