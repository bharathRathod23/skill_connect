"""
Postgres-backed PaymentRepo (payments table, V4).
"""
from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import text
from sqlalchemy.engine import Engine

from skillconnect.payments.models import Payment, PaymentMethod, PaymentStatus, RefundStatus
from skillconnect.payments.payment_repo import PLATFORM_COMMISSION_RATE, PaymentRepo

_COLUMNS = (
    "id, booking_id, buyer_id, seller_id, amount_paise, method, status, gateway_ref, "
    "platform_commission_paise, seller_payout_paise, refund_status, gst_invoice_number"
)


def _row_to_payment(row) -> Payment:
    return Payment(
        id=row.id,
        booking_id=row.booking_id,
        buyer_id=row.buyer_id,
        seller_id=row.seller_id,
        amount_paise=row.amount_paise,
        method=PaymentMethod(row.method),
        status=PaymentStatus(row.status),
        gateway_ref=row.gateway_ref,
        platform_commission_paise=row.platform_commission_paise,
        seller_payout_paise=row.seller_payout_paise,
        refund_status=RefundStatus(row.refund_status),
        gst_invoice_number=row.gst_invoice_number,
    )


class PostgresPaymentRepo(PaymentRepo):
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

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
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "INSERT INTO payments (id, booking_id, buyer_id, seller_id, amount_paise, "
                    "method, gateway_ref, platform_commission_paise, seller_payout_paise) "
                    "VALUES (:id, :booking_id, :buyer_id, :seller_id, :amount_paise, "
                    ":method, :gateway_ref, :commission, :payout) "
                    f"RETURNING {_COLUMNS}"
                ),
                {
                    "id": str(uuid.uuid4()),
                    "booking_id": booking_id,
                    "buyer_id": buyer_id,
                    "seller_id": seller_id,
                    "amount_paise": amount_paise,
                    "method": method.value,
                    "gateway_ref": gateway_ref,
                    "commission": commission,
                    "payout": payout,
                },
            ).one()
        return _row_to_payment(row)

    def get_by_id(self, payment_id: str) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_COLUMNS} FROM payments WHERE id = :id"),
                {"id": payment_id},
            ).one_or_none()
        return _row_to_payment(row) if row else None

    def get_by_booking(self, booking_id: str) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    f"SELECT {_COLUMNS} FROM payments WHERE booking_id = :bid "
                    "ORDER BY created_at DESC LIMIT 1"
                ),
                {"bid": booking_id},
            ).one_or_none()
        return _row_to_payment(row) if row else None

    def get_by_gateway_ref(self, gateway_ref: str) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(f"SELECT {_COLUMNS} FROM payments WHERE gateway_ref = :ref"),
                {"ref": gateway_ref},
            ).one_or_none()
        return _row_to_payment(row) if row else None

    def update_status(self, payment_id: str, status: PaymentStatus) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE payments SET status = :status, updated_at = NOW() "
                    f"WHERE id = :id RETURNING {_COLUMNS}"
                ),
                {"status": status.value, "id": payment_id},
            ).one_or_none()
        return _row_to_payment(row) if row else None

    def set_refund_status(self, payment_id: str, refund_status: RefundStatus) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE payments SET refund_status = :rs, updated_at = NOW() "
                    f"WHERE id = :id RETURNING {_COLUMNS}"
                ),
                {"rs": refund_status.value, "id": payment_id},
            ).one_or_none()
        return _row_to_payment(row) if row else None

    def set_invoice(self, payment_id: str, invoice_number: str) -> Optional[Payment]:
        with self._engine.begin() as conn:
            row = conn.execute(
                text(
                    "UPDATE payments SET gst_invoice_number = :inv, updated_at = NOW() "
                    f"WHERE id = :id RETURNING {_COLUMNS}"
                ),
                {"inv": invoice_number, "id": payment_id},
            ).one_or_none()
        return _row_to_payment(row) if row else None
