"""
GST invoice generation for payments.
"""
from __future__ import annotations

import random
from datetime import datetime, timezone

from skillconnect.payments.models import GSTInvoice, Payment

GST_RATE: float = 0.18


def generate_invoice(payment: Payment, booking_id: str, buyer_id: str) -> GSTInvoice:
    """Generate a GST invoice for a confirmed payment."""
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    random_suffix = f"{random.randint(0, 999999):06d}"
    invoice_number = f"INV-{date_str}-{random_suffix}"

    gst_paise = round(payment.amount_paise * GST_RATE)
    total_paise = payment.amount_paise + gst_paise

    return GSTInvoice(
        invoice_number=invoice_number,
        booking_id=booking_id,
        payment_id=payment.id,
        buyer_id=buyer_id,
        amount_paise=payment.amount_paise,
        gst_paise=gst_paise,
        total_paise=total_paise,
        issued_at=datetime.now(timezone.utc).isoformat(),
    )
