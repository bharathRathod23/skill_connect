"""
Integration smoke tests for all new P0 modules.
Uses create_app() with all InMemory repos — no DB or external services required.
"""
import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app

# ── shared fixtures ────────────────────────────────────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    yield  # no-op override


@pytest.fixture
def client():
    return TestClient(create_app())


SELLER_ID = "seller-001"
BUYER_ID = "buyer-001"

BASE_LISTING = {
    "seller_id": SELLER_ID,
    "title": "Yoga for Beginners",
    "description": "Morning yoga sessions at your home.",
    "category": "fitness",
    "duration_minutes": 60,
    "price_paise": 80000,
    "location_type": "buyer_home",
    "city": "Pune",
    "languages": ["English", "Hindi"],
}


# ── helper ─────────────────────────────────────────────────────────────────────

def make_listing(client) -> str:
    r = client.post("/api/v1/listings", json=BASE_LISTING)
    assert r.status_code == 201
    return r.json()["listing_id"]


def make_booking(client, listing_id, instant=True) -> str:
    r = client.post("/api/v1/bookings", json={
        "listing_id": listing_id,
        "buyer_id": BUYER_ID,
        "seller_id": SELLER_ID,
        "slot_date": "2026-09-15",
        "slot_time": "10:00",
        "duration_minutes": 60,
        "price_paise": 80000,
        "session_location": "buyer_home",
        "instant": instant,
        "notes": "Please bring a mat.",
    })
    assert r.status_code == 201
    return r.json()["booking_id"]


# ── Booking & Availability ─────────────────────────────────────────────────────

def test_set_and_get_availability(client):
    r = client.put(f"/api/v1/availability/{SELLER_ID}", json={
        "slots": [{"weekday": 0, "start_time": "09:00", "end_time": "12:00"}]
    })
    assert r.status_code == 200
    r2 = client.get(f"/api/v1/availability/{SELLER_ID}")
    assert r2.status_code == 200
    assert len(r2.json()["slots"]) == 1


def test_instant_booking_auto_confirmed(client):
    lid = make_listing(client)
    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": BUYER_ID, "seller_id": SELLER_ID,
        "slot_date": "2026-09-20", "slot_time": "11:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "online", "instant": True, "notes": "",
    })
    assert r.status_code == 201
    assert r.json()["status"] == "confirmed"


def test_request_booking_pending(client):
    lid = make_listing(client)
    bid = make_booking(client, lid, instant=False)
    r = client.get(f"/api/v1/bookings/{bid}")
    assert r.json()["status"] == "pending_approval"


def test_seller_approves_booking(client):
    lid = make_listing(client)
    bid = make_booking(client, lid, instant=False)
    r = client.post(f"/api/v1/bookings/{bid}/respond", json={"action": "approve"})
    assert r.status_code == 200
    assert r.json()["status"] == "confirmed"


def test_seller_declines_booking(client):
    lid = make_listing(client)
    bid = make_booking(client, lid, instant=False)
    r = client.post(f"/api/v1/bookings/{bid}/respond", json={"action": "decline"})
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_cancel_booking(client):
    lid = make_listing(client)
    bid = make_booking(client, lid)
    r = client.post(f"/api/v1/bookings/{bid}/cancel", json={"cancelled_by": BUYER_ID})
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_user_bookings(client):
    lid = make_listing(client)
    make_booking(client, lid)
    r = client.get(f"/api/v1/bookings/user/{BUYER_ID}")
    assert r.status_code == 200
    assert len(r.json()["bookings"]) >= 1


# ── Payments ───────────────────────────────────────────────────────────────────

def test_payment_initiate_and_confirm(client):
    r = client.post("/api/v1/payments/initiate", json={
        "booking_id": "bk-001", "buyer_id": BUYER_ID, "seller_id": SELLER_ID,
        "amount_paise": 80000, "method": "upi",
    })
    assert r.status_code == 201
    pid = r.json()["payment_id"]
    assert r.json()["status"] == "initiated"

    r2 = client.post(f"/api/v1/payments/{pid}/confirm")
    assert r2.status_code == 200
    assert r2.json()["status"] == "held_in_escrow"
    assert r2.json()["gst_invoice_number"] != ""


def test_payment_release(client):
    r = client.post("/api/v1/payments/initiate", json={
        "booking_id": "bk-002", "buyer_id": BUYER_ID, "seller_id": SELLER_ID,
        "amount_paise": 50000, "method": "card",
    })
    pid = r.json()["payment_id"]
    client.post(f"/api/v1/payments/{pid}/confirm")
    r2 = client.post(f"/api/v1/payments/{pid}/release")
    assert r2.status_code == 200
    assert r2.json()["status"] == "released_to_seller"


def test_commission_calculation(client):
    r = client.post("/api/v1/payments/initiate", json={
        "booking_id": "bk-003", "buyer_id": BUYER_ID, "seller_id": SELLER_ID,
        "amount_paise": 100000, "method": "upi",
    })
    data = r.json()
    assert data["platform_commission_paise"] == 12000   # 12%
    assert data["seller_payout_paise"] == 88000         # 88%


def test_refund(client):
    r = client.post("/api/v1/payments/initiate", json={
        "booking_id": "bk-004", "buyer_id": BUYER_ID, "seller_id": SELLER_ID,
        "amount_paise": 60000, "method": "upi",
    })
    pid = r.json()["payment_id"]
    r2 = client.post("/api/v1/payments/refund", json={"payment_id": pid})
    assert r2.status_code == 200
    assert r2.json()["status"] == "refunded"


# ── Chat ───────────────────────────────────────────────────────────────────────

def test_send_and_receive_messages(client):
    r = client.post("/api/v1/chat/booking-xyz/messages", json={
        "sender_id": BUYER_ID, "text": "Hello, looking forward to the session!"
    })
    assert r.status_code == 201

    r2 = client.get("/api/v1/chat/booking-xyz")
    assert r2.status_code == 200
    msgs = r2.json()["messages"]
    assert len(msgs) == 1
    assert msgs[0]["text"] == "Hello, looking forward to the session!"


def test_phone_masking_in_chat(client):
    r = client.post("/api/v1/chat/booking-mask/messages", json={
        "sender_id": SELLER_ID, "text": "Call me at +919876543210 or 9876543210"
    })
    assert r.status_code == 201
    stored = client.get("/api/v1/chat/booking-mask").json()["messages"][0]["text"]
    assert "9876543210" not in stored
    assert "[PHONE MASKED]" in stored


# ── Reviews ────────────────────────────────────────────────────────────────────

def test_submit_and_fetch_review(client):
    lid = make_listing(client)
    r = client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-001", "listing_id": lid,
        "reviewer_id": BUYER_ID, "reviewee_id": SELLER_ID,
        "rating": 5, "text": "Excellent session!",
    })
    assert r.status_code == 201

    r2 = client.get(f"/api/v1/reviews/listing/{lid}")
    assert r2.status_code == 200
    reviews = r2.json()["reviews"]
    assert len(reviews) == 1
    assert reviews[0]["rating"] == 5


def test_review_updates_listing_rating(client):
    lid = make_listing(client)
    client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-002", "listing_id": lid,
        "reviewer_id": BUYER_ID, "reviewee_id": SELLER_ID,
        "rating": 4, "text": "Great!",
    })
    listing = client.get(f"/api/v1/listings/{lid}").json()
    assert listing["avg_rating"] == 4.0
    assert listing["review_count"] == 1


def test_review_invalid_rating(client):
    lid = make_listing(client)
    r = client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-bad", "listing_id": lid,
        "reviewer_id": BUYER_ID, "reviewee_id": SELLER_ID,
        "rating": 6, "text": "Too high",
    })
    assert r.status_code == 422


# ── Trust & Safety ─────────────────────────────────────────────────────────────

def test_file_report(client):
    r = client.post("/api/v1/reports", json={
        "reporter_id": BUYER_ID, "reported_id": SELLER_ID,
        "reason": "fraudulent_listing", "details": "Listing photos are fake.",
    })
    assert r.status_code == 201
    assert r.json()["report_id"] is not None


def test_create_dispute(client):
    r = client.post("/api/v1/disputes", json={
        "booking_id": "bk-dispute-001", "raised_by": BUYER_ID,
        "description": "Seller did not show up.", "evidence_urls": [],
    })
    assert r.status_code == 201
    did = r.json()["dispute_id"]
    r2 = client.get(f"/api/v1/disputes/{did}")
    assert r2.json()["status"] == "open"


def test_strike_system_suspension(client):
    uid = "bad-seller-001"
    for i in range(3):
        r = client.post("/api/v1/strikes", json={
            "user_id": uid, "reason": "policy_violation",
            "note": f"Strike {i+1}",
        })
        assert r.status_code == 201
    # third strike should trigger suspension
    assert r.json()["suspended"] is True


# ── Revenue ────────────────────────────────────────────────────────────────────

def test_free_tier_default(client):
    r = client.get(f"/api/v1/revenue/subscription/{SELLER_ID}")
    assert r.status_code == 200
    assert r.json()["tier"] == "free"


def test_upgrade_to_pro(client):
    r = client.post(f"/api/v1/revenue/subscription/{SELLER_ID}/upgrade")
    assert r.status_code == 200
    data = r.json()
    assert data["subscription"]["tier"] == "pro"
    assert data["amount_charged_paise"] == 29900
