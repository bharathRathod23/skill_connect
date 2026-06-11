"""
Payment repository abstraction and in-memory implementation.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import Optional

from skillconnect.payments.models import Payment, PaymentMethod, PaymentStatus, RefundStatus

PLATFORM_COMMISSION_RATE: float = 0.12


class PaymentRepo(ABC):
    @abstractmethod
    def create(
        self,
        booking_id: str,
        buyer_id: str,
        seller_id: str,
        amount_paise: int,
        method: PaymentMethod,
        gateway_ref: str,
    ) -> Payment: ...

    @abstractmethod
    def get_by_id(self, payment_id: str) -> Optional[Payment]: ...

    @abstractmethod
    def get_by_booking(self, booking_id: str) -> Optional[Payment]: ...

    @abstractmethod
    def get_by_gateway_ref(self, gateway_ref: str) -> Optional[Payment]: ...

    @abstractmethod
    def update_status(self, payment_id: str, status: PaymentStatus) -> Optional[Payment]: ...

    @abstractmethod
    def set_refund_status(self, payment_id: str, refund_status: RefundStatus) -> Optional[Payment]: ...

    @abstractmethod
    def set_invoice(self, payment_id: str, invoice_number: str) -> Optional[Payment]: ...


class InMemoryPaymentRepo(PaymentRepo):
    """Thread-unsafe in-memory store for tests and sandbox."""

    def __init__(self) -> None:
        self._payments: dict[str, Payment] = {}

    def create(
        self,
        booking_id: str,
        buyer_id: str,
        seller_id: str,
        amount_paise: int,
        method: PaymentMethod,
        gateway_ref: str,
    ) -> Payment:
        commission = round(amount_paise * PLATFORM_COMMISSION_RATE)
        payout = amount_paise - commission
        payment = Payment(
            id=str(uuid.uuid4()),
            booking_id=booking_id,
            buyer_id=buyer_id,
            seller_id=seller_id,
            amount_paise=amount_paise,
            method=method,
            gateway_ref=gateway_ref,
            platform_commission_paise=commission,
            seller_payout_paise=payout,
        )
        self._payments[payment.id] = payment
        return payment

    def get_by_id(self, payment_id: str) -> Optional[Payment]:
        return self._payments.get(payment_id)

    def get_by_booking(self, booking_id: str) -> Optional[Payment]:
        for payment in self._payments.values():
            if payment.booking_id == booking_id:
                return payment
        return None

    def get_by_gateway_ref(self, gateway_ref: str) -> Optional[Payment]:
        for payment in self._payments.values():
            if payment.gateway_ref == gateway_ref:
                return payment
        return None

    def update_status(self, payment_id: str, status: PaymentStatus) -> Optional[Payment]:
        payment = self._payments.get(payment_id)
        if payment is None:
            return None
        payment.status = status
        return payment

    def set_refund_status(self, payment_id: str, refund_status: RefundStatus) -> Optional[Payment]:
        payment = self._payments.get(payment_id)
        if payment is None:
            return None
        payment.refund_status = refund_status
        return payment

    def set_invoice(self, payment_id: str, invoice_number: str) -> Optional[Payment]:
        payment = self._payments.get(payment_id)
        if payment is None:
            return None
        payment.gst_invoice_number = invoice_number
        return payment
