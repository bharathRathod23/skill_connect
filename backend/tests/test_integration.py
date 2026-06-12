"""
Integration smoke tests for all P0 modules under session-token auth.
Uses create_app() with all InMemory repos — no DB or external services required.
"""
import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app
from skillconnect.onboarding.otp_store import InMemoryOTPStore
from skillconnect.onboarding.sms import FakeSMSGateway

from tests.api_helpers import onboard

ADMIN_KEY = "test-admin-key"

# ── shared fixtures ────────────────────────────────────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def clean_test_db():
    yield  # no-op override


@pytest.fixture
def client():
    return TestClient(
        create_app(
            sms_gateway=FakeSMSGateway(),
            otp_store=InMemoryOTPStore(),
            admin_api_key=ADMIN_KEY,
        )
    )


@pytest.fixture
def seller(client):
    """(seller_id, auth headers)"""
    return onboard(client, "+919876500301", "seller")


@pytest.fixture
def buyer(client):
    """(buyer_id, auth headers)"""
    return onboard(client, "+919876500302", "buyer")


def base_listing(seller_id: str) -> dict:
    return {
        "seller_id": seller_id,
        "title": "Yoga for Beginners",
        "description": "Morning yoga sessions at your home.",
        "category": "fitness",
        "duration_minutes": 60,
        "price_paise": 80000,
        "location_type": "buyer_home",
        "city": "Pune",
        "languages": ["English", "Hindi"],
    }


# ── helpers ────────────────────────────────────────────────────────────────────

def make_listing(client, seller) -> str:
    seller_id, headers = seller
    r = client.post("/api/v1/listings", json=base_listing(seller_id), headers=headers)
    assert r.status_code == 201
    return r.json()["listing_id"]


def make_booking(client, listing_id, buyer, seller, instant=True) -> str:
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/bookings", json={
        "listing_id": listing_id,
        "buyer_id": buyer_id,
        "seller_id": seller_id,
        "slot_date": "2026-09-15",
        "slot_time": "10:00",
        "duration_minutes": 60,
        "price_paise": 80000,
        "session_location": "buyer_home",
        "instant": instant,
        "notes": "Please bring a mat.",
        "address": "Flat 4B, 12 MG Road, Pune",
    }, headers=buyer_h)
    assert r.status_code == 201
    return r.json()["booking_id"]


def make_payment(client, buyer, seller, booking_id="bk-001", amount=80000, method="upi"):
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/payments/initiate", json={
        "booking_id": booking_id, "buyer_id": buyer_id, "seller_id": seller_id,
        "amount_paise": amount, "method": method,
    }, headers=buyer_h)
    assert r.status_code == 201
    return r.json()


# ── Ops ────────────────────────────────────────────────────────────────────────

def test_health_endpoint(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "database": "not_configured"}


def test_responses_carry_request_id(client):
    r = client.get("/health")
    assert r.headers.get("X-Request-ID")


# ── Auth enforcement ───────────────────────────────────────────────────────────

def test_protected_endpoint_rejects_missing_token(client, seller):
    seller_id, _ = seller
    r = client.post("/api/v1/listings", json=base_listing(seller_id))
    assert r.status_code == 401


def test_protected_endpoint_rejects_garbage_token(client, seller):
    seller_id, _ = seller
    r = client.post(
        "/api/v1/listings",
        json=base_listing(seller_id),
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert r.status_code == 401


def test_x_session_token_works_when_authorization_stripped(client, seller):
    """Corporate proxies/extensions strip Authorization; the same JWT in
    X-Session-Token must authenticate identically."""
    seller_id, headers = seller
    token = headers["Authorization"].removeprefix("Bearer ")
    r = client.post(
        "/api/v1/listings",
        json=base_listing(seller_id),
        headers={"X-Session-Token": token},  # no Authorization at all
    )
    assert r.status_code == 201


def test_x_session_token_invalid_rejected(client, seller):
    seller_id, _ = seller
    r = client.post(
        "/api/v1/listings",
        json=base_listing(seller_id),
        headers={"X-Session-Token": "tampered.jwt.value"},
    )
    assert r.status_code == 401


def test_cannot_act_as_another_user(client, seller, buyer):
    """A buyer must not be able to create listings for the seller."""
    seller_id, _ = seller
    _, buyer_h = buyer
    r = client.post("/api/v1/listings", json=base_listing(seller_id), headers=buyer_h)
    assert r.status_code == 403


def test_cannot_mutate_another_users_listing(client, seller, buyer):
    lid = make_listing(client, seller)
    _, buyer_h = buyer
    assert client.patch(
        f"/api/v1/listings/{lid}", json={"price_paise": 1}, headers=buyer_h
    ).status_code == 403
    assert client.delete(f"/api/v1/listings/{lid}", headers=buyer_h).status_code == 403


# ── Booking & Availability ─────────────────────────────────────────────────────

def test_set_and_get_availability(client, seller):
    seller_id, seller_h = seller
    r = client.put(f"/api/v1/availability/{seller_id}", json={
        "slots": [{"weekday": 0, "start_time": "09:00", "end_time": "12:00"}]
    }, headers=seller_h)
    assert r.status_code == 200
    r2 = client.get(f"/api/v1/availability/{seller_id}")  # public read
    assert r2.status_code == 200
    assert len(r2.json()["slots"]) == 1


def test_cannot_set_another_sellers_availability(client, seller, buyer):
    seller_id, _ = seller
    _, buyer_h = buyer
    r = client.put(f"/api/v1/availability/{seller_id}", json={
        "slots": [{"weekday": 0, "start_time": "09:00", "end_time": "12:00"}]
    }, headers=buyer_h)
    assert r.status_code == 403


def test_instant_booking_auto_confirmed(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-20", "slot_time": "11:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "online", "instant": True, "notes": "",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["status"] == "confirmed"
    # bookings are enriched with what was booked and who is on each side
    assert r.json()["listing_title"] == "Yoga for Beginners"
    assert r.json()["listing_category"] == "fitness"
    assert r.json()["buyer_phone"].endswith("0302") and "•" in r.json()["buyer_phone"]
    assert r.json()["seller_phone"].endswith("0301") and "•" in r.json()["seller_phone"]
    # full numbers must never appear
    assert "+919876500302" not in r.text and "+919876500301" not in r.text


def test_request_booking_pending(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller, instant=False)
    _, buyer_h = buyer
    r = client.get(f"/api/v1/bookings/{bid}", headers=buyer_h)
    assert r.json()["status"] == "pending_approval"


def test_seller_approves_booking(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller, instant=False)
    _, seller_h = seller
    r = client.post(f"/api/v1/bookings/{bid}/respond", json={"action": "approve"}, headers=seller_h)
    assert r.status_code == 200
    assert r.json()["status"] == "confirmed"


def test_buyer_cannot_approve_own_booking(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller, instant=False)
    _, buyer_h = buyer
    r = client.post(f"/api/v1/bookings/{bid}/respond", json={"action": "approve"}, headers=buyer_h)
    assert r.status_code == 403


def test_seller_declines_booking(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller, instant=False)
    _, seller_h = seller
    r = client.post(f"/api/v1/bookings/{bid}/respond", json={"action": "decline"}, headers=seller_h)
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_cancel_booking(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller)
    buyer_id, buyer_h = buyer
    r = client.post(
        f"/api/v1/bookings/{bid}/cancel",
        json={"cancelled_by": buyer_id},
        headers=buyer_h,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"


def test_seller_location_listing_requires_address(client, seller):
    seller_id, headers = seller
    body = {**base_listing(seller_id), "location_type": "seller_location"}
    r = client.post("/api/v1/listings", json=body, headers=headers)
    assert r.status_code == 422  # no address given

    body["address"] = "Studio 7, 100ft Road, Indiranagar, Bengaluru"
    r = client.post("/api/v1/listings", json=body, headers=headers)
    assert r.status_code == 201
    assert r.json()["address"] == "Studio 7, 100ft Road, Indiranagar, Bengaluru"


def test_buyer_home_booking_requires_address(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    body = {
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-22", "slot_time": "10:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "buyer_home", "instant": True, "notes": "",
    }
    r = client.post("/api/v1/bookings", json=body, headers=buyer_h)
    assert r.status_code == 422
    assert "address" in r.json()["detail"].lower()

    r = client.post("/api/v1/bookings", json={**body, "address": "Flat 9, Koramangala"}, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["address"] == "Flat 9, Koramangala"


def test_seller_location_booking_uses_listing_address(client, seller, buyer):
    """Both parties see the seller's address on the booking."""
    seller_id, seller_h = seller
    buyer_id, buyer_h = buyer
    lid = client.post("/api/v1/listings", json={
        **base_listing(seller_id),
        "location_type": "seller_location",
        "address": "Studio 7, Indiranagar, Bengaluru",
    }, headers=seller_h).json()["listing_id"]

    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-23", "slot_time": "10:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "seller_location", "instant": True, "notes": "",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["address"] == "Studio 7, Indiranagar, Bengaluru"


def test_coordinates_flow_from_listing_to_booking(client, seller, buyer):
    """Exact pins beat fuzzy geocoding: listing coordinates are copied onto
    seller_location bookings; buyer coordinates are stored on buyer_home."""
    seller_id, seller_h = seller
    buyer_id, buyer_h = buyer
    lid = client.post("/api/v1/listings", json={
        **base_listing(seller_id),
        "location_type": "seller_location",
        "address": "Studio 7, Indiranagar, Bengaluru",
        "latitude": 12.9716, "longitude": 77.6412,
    }, headers=seller_h).json()["listing_id"]

    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-25", "slot_time": "10:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "seller_location", "instant": True, "notes": "",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["latitude"] == 12.9716
    assert r.json()["longitude"] == 77.6412

    # buyer_home: buyer's own pin is stored
    lid2 = make_listing(client, seller)
    r2 = client.post("/api/v1/bookings", json={
        "listing_id": lid2, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-26", "slot_time": "10:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "buyer_home", "instant": True, "notes": "",
        "address": "Flat 9, Koramangala", "latitude": 12.9352, "longitude": 77.6245,
    }, headers=buyer_h)
    assert r2.status_code == 201
    assert r2.json()["latitude"] == 12.9352


def test_invalid_coordinates_rejected(client, seller):
    seller_id, headers = seller
    r = client.post("/api/v1/listings", json={
        **base_listing(seller_id), "latitude": 123.0, "longitude": 77.0,
    }, headers=headers)
    assert r.status_code == 422


def test_online_booking_needs_no_address(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-24", "slot_time": "10:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "online", "instant": True, "notes": "",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["address"] == ""


def test_booking_time_with_seconds_normalized(client, seller, buyer):
    """Browsers' <input type=time> may emit HH:MM:SS; the API must accept it
    and store HH:MM (the schema's 5-char contract)."""
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-21", "slot_time": "15:42:00",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "buyer_home", "instant": True, "notes": "", "address": "12 MG Road, Pune",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["slot_time"] == "15:42"


def test_booking_garbage_time_rejected(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/bookings", json={
        "listing_id": lid, "buyer_id": buyer_id, "seller_id": seller_id,
        "slot_date": "2026-09-21", "slot_time": "25:99",
        "duration_minutes": 60, "price_paise": 80000,
        "session_location": "buyer_home", "instant": True, "notes": "", "address": "12 MG Road, Pune",
    }, headers=buyer_h)
    assert r.status_code == 422


def test_user_bookings(client, seller, buyer):
    lid = make_listing(client, seller)
    make_booking(client, lid, buyer, seller)
    buyer_id, buyer_h = buyer
    r = client.get(f"/api/v1/bookings/user/{buyer_id}", headers=buyer_h)
    assert r.status_code == 200
    assert len(r.json()["bookings"]) >= 1


def test_stranger_cannot_view_booking(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller)
    _, stranger_h = onboard(client, "+919876500399", "buyer")
    assert client.get(f"/api/v1/bookings/{bid}", headers=stranger_h).status_code == 403


# ── Payments ───────────────────────────────────────────────────────────────────

def test_payment_initiate_and_confirm(client, seller, buyer):
    data = make_payment(client, buyer, seller, "bk-001")
    assert data["status"] == "initiated"
    _, buyer_h = buyer
    r2 = client.post(f"/api/v1/payments/{data['payment_id']}/confirm", headers=buyer_h)
    assert r2.status_code == 200
    assert r2.json()["status"] == "held_in_escrow"
    assert r2.json()["gst_invoice_number"] != ""


def test_payment_release(client, seller, buyer):
    data = make_payment(client, buyer, seller, "bk-002", amount=50000, method="card")
    pid = data["payment_id"]
    _, buyer_h = buyer
    _, seller_h = seller
    client.post(f"/api/v1/payments/{pid}/confirm", headers=buyer_h)
    # release is the seller's action — buyer must be rejected
    assert client.post(f"/api/v1/payments/{pid}/release", headers=buyer_h).status_code == 403
    r2 = client.post(f"/api/v1/payments/{pid}/release", headers=seller_h)
    assert r2.status_code == 200
    assert r2.json()["status"] == "released_to_seller"


def test_commission_calculation(client, seller, buyer):
    data = make_payment(client, buyer, seller, "bk-003", amount=100000)
    assert data["platform_commission_paise"] == 12000   # 12%
    assert data["seller_payout_paise"] == 88000         # 88%


def test_refund(client, seller, buyer):
    data = make_payment(client, buyer, seller, "bk-004", amount=60000)
    _, buyer_h = buyer
    r2 = client.post(
        "/api/v1/payments/refund", json={"payment_id": data["payment_id"]}, headers=buyer_h
    )
    assert r2.status_code == 200
    assert r2.json()["status"] == "refunded"


# ── Chat ───────────────────────────────────────────────────────────────────────

def test_send_and_receive_messages(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller)
    buyer_id, buyer_h = buyer
    r = client.post(f"/api/v1/chat/{bid}/messages", json={
        "sender_id": buyer_id, "text": "Hello, looking forward to the session!"
    }, headers=buyer_h)
    assert r.status_code == 201

    _, seller_h = seller
    r2 = client.get(f"/api/v1/chat/{bid}", headers=seller_h)
    assert r2.status_code == 200
    msgs = r2.json()["messages"]
    assert len(msgs) == 1
    assert msgs[0]["text"] == "Hello, looking forward to the session!"


def test_stranger_cannot_read_chat(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller)
    _, stranger_h = onboard(client, "+919876500398", "buyer")
    assert client.get(f"/api/v1/chat/{bid}", headers=stranger_h).status_code == 403


def test_phone_masking_in_chat(client, seller, buyer):
    lid = make_listing(client, seller)
    bid = make_booking(client, lid, buyer, seller)
    seller_id, seller_h = seller
    r = client.post(f"/api/v1/chat/{bid}/messages", json={
        "sender_id": seller_id, "text": "Call me at +919876543210 or 9876543210"
    }, headers=seller_h)
    assert r.status_code == 201
    stored = client.get(f"/api/v1/chat/{bid}", headers=seller_h).json()["messages"][0]["text"]
    assert "9876543210" not in stored
    assert "[PHONE MASKED]" in stored


# ── Reviews ────────────────────────────────────────────────────────────────────

def test_submit_and_fetch_review(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-001", "listing_id": lid,
        "reviewer_id": buyer_id, "reviewee_id": seller_id,
        "rating": 5, "text": "Excellent session!",
    }, headers=buyer_h)
    assert r.status_code == 201

    r2 = client.get(f"/api/v1/reviews/listing/{lid}")  # public read
    assert r2.status_code == 200
    reviews = r2.json()["reviews"]
    assert len(reviews) == 1
    assert reviews[0]["rating"] == 5


def test_review_updates_listing_rating(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-002", "listing_id": lid,
        "reviewer_id": buyer_id, "reviewee_id": seller_id,
        "rating": 4, "text": "Great!",
    }, headers=buyer_h)
    listing = client.get(f"/api/v1/listings/{lid}").json()
    assert listing["avg_rating"] == 4.0
    assert listing["review_count"] == 1


def test_review_invalid_rating(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-bad", "listing_id": lid,
        "reviewer_id": buyer_id, "reviewee_id": seller_id,
        "rating": 6, "text": "Too high",
    }, headers=buyer_h)
    assert r.status_code == 422


def test_cannot_review_as_someone_else(client, seller, buyer):
    lid = make_listing(client, seller)
    buyer_id, _ = buyer
    seller_id, seller_h = seller
    r = client.post("/api/v1/reviews", json={
        "booking_id": "bk-rev-003", "listing_id": lid,
        "reviewer_id": buyer_id, "reviewee_id": seller_id,
        "rating": 5, "text": "Fake glowing review",
    }, headers=seller_h)
    assert r.status_code == 403


# ── Trust & Safety ─────────────────────────────────────────────────────────────

def test_file_report(client, seller, buyer):
    buyer_id, buyer_h = buyer
    seller_id, _ = seller
    r = client.post("/api/v1/reports", json={
        "reporter_id": buyer_id, "reported_id": seller_id,
        "reason": "fraudulent_listing", "details": "Listing photos are fake.",
    }, headers=buyer_h)
    assert r.status_code == 201
    assert r.json()["report_id"] is not None


def test_create_dispute(client, buyer):
    buyer_id, buyer_h = buyer
    r = client.post("/api/v1/disputes", json={
        "booking_id": "bk-dispute-001", "raised_by": buyer_id,
        "description": "Seller did not show up.", "evidence_urls": [],
    }, headers=buyer_h)
    assert r.status_code == 201
    did = r.json()["dispute_id"]
    r2 = client.get(f"/api/v1/disputes/{did}", headers=buyer_h)
    assert r2.json()["status"] == "open"


def test_strike_system_suspension(client):
    uid = "bad-seller-001"
    admin_h = {"X-Admin-Key": ADMIN_KEY}
    for i in range(3):
        r = client.post("/api/v1/strikes", json={
            "user_id": uid, "reason": "policy_violation",
            "note": f"Strike {i+1}",
        }, headers=admin_h)
        assert r.status_code == 201
    # third strike should trigger suspension
    assert r.json()["suspended"] is True


def test_strikes_require_admin_key(client, buyer):
    _, buyer_h = buyer
    r = client.post("/api/v1/strikes", json={
        "user_id": "x", "reason": "policy_violation", "note": "",
    }, headers={**buyer_h, "X-Admin-Key": "wrong-key"})
    assert r.status_code == 403


# ── Revenue ────────────────────────────────────────────────────────────────────

def test_free_tier_default(client, seller):
    seller_id, seller_h = seller
    r = client.get(f"/api/v1/revenue/subscription/{seller_id}", headers=seller_h)
    assert r.status_code == 200
    assert r.json()["tier"] == "free"


def test_upgrade_to_pro(client, seller):
    seller_id, seller_h = seller
    r = client.post(f"/api/v1/revenue/subscription/{seller_id}/upgrade", headers=seller_h)
    assert r.status_code == 200
    data = r.json()
    assert data["subscription"]["tier"] == "pro"
    assert data["amount_charged_paise"] == 29900


def test_cannot_touch_anothers_subscription(client, seller, buyer):
    seller_id, _ = seller
    _, buyer_h = buyer
    r = client.post(f"/api/v1/revenue/subscription/{seller_id}/upgrade", headers=buyer_h)
    assert r.status_code == 403
