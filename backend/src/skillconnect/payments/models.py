"""
Payment domain models and enums.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class PaymentStatus(str, Enum):
    initiated = "initiated"
    held_in_escrow = "held_in_escrow"
    released_to_seller = "released_to_seller"
    refunded = "refunded"
    failed = "failed"


class PaymentMethod(str, Enum):
    upi = "upi"
    card = "card"
    net_banking = "net_banking"


class RefundStatus(str, Enum):
    none = "none"
    requested = "requested"
    processed = "processed"


@dataclass
class Payment:
    id: str
    booking_id: str
    buyer_id: str
    seller_id: str
    amount_paise: int
    method: PaymentMethod
    status: PaymentStatus = PaymentStatus.initiated
    gateway_ref: str = ""
    platform_commission_paise: int = 0
    seller_payout_paise: int = 0
    refund_status: RefundStatus = RefundStatus.none
    gst_invoice_number: str = ""


@dataclass
class GSTInvoice:
    invoice_number: str
    booking_id: str
    payment_id: str
    buyer_id: str
    amount_paise: int
    gst_paise: int       # 18% of amount
    total_paise: int     # amount + gst
    issued_at: str       # ISO datetime string
