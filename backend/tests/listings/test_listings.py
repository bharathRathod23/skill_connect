"""Tests for skill listings CRUD and search (under session-token auth)."""
import pytest
from fastapi.testclient import TestClient

from skillconnect.app import create_app
from skillconnect.listings.listing_repo import InMemoryListingRepo
from skillconnect.onboarding.otp_store import InMemoryOTPStore
from skillconnect.onboarding.sms import FakeSMSGateway
from skillconnect.onboarding.user_repo import InMemoryUserRepo

from tests.api_helpers import onboard


@pytest.fixture
def client():
    app = create_app(
        sms_gateway=FakeSMSGateway(),
        otp_store=InMemoryOTPStore(),
        user_repo=InMemoryUserRepo(),
        listing_repo=InMemoryListingRepo(),
    )
    return TestClient(app)


@pytest.fixture
def seller(client):
    """(seller_id, auth headers)"""
    return onboard(client, "+919876500401", "seller")


def base_listing(seller_id: str) -> dict:
    return {
        "seller_id": seller_id,
        "title": "Home Cooking Masterclass",
        "description": "Learn authentic Indian recipes in your own kitchen.",
        "category": "cooking",
        "duration_minutes": 90,
        "price_paise": 50000,  # INR 500
        "location_type": "buyer_home",
        "city": "Mumbai",
        "languages": ["Hindi", "English"],
    }


def create(client, seller, **overrides) -> dict:
    seller_id, headers = seller
    body = {**base_listing(seller_id), **overrides}
    r = client.post("/api/v1/listings", json=body, headers=headers)
    assert r.status_code == 201
    return r.json()


def test_get_categories(client):
    r = client.get("/api/v1/listings/categories")
    assert r.status_code == 200
    cats = r.json()["categories"]
    assert "cooking" in cats
    assert "fitness" in cats
    assert len(cats) == 8


def test_create_listing(client, seller):
    data = create(client, seller)
    assert data["title"] == "Home Cooking Masterclass"
    assert data["price_inr"] == 500.0
    assert data["category"] == "cooking"
    assert data["listing_id"] is not None


def test_create_listing_requires_auth(client, seller):
    seller_id, _ = seller
    r = client.post("/api/v1/listings", json=base_listing(seller_id))
    assert r.status_code == 401


def test_get_listing(client, seller):
    lid = create(client, seller)["listing_id"]
    r = client.get(f"/api/v1/listings/{lid}")  # public read
    assert r.status_code == 200
    assert r.json()["listing_id"] == lid


def test_get_listing_not_found(client):
    r = client.get("/api/v1/listings/nonexistent")
    assert r.status_code == 404


def test_update_listing(client, seller):
    _, headers = seller
    lid = create(client, seller)["listing_id"]
    r = client.patch(
        f"/api/v1/listings/{lid}",
        json={"price_paise": 75000, "city": "Delhi"},
        headers=headers,
    )
    assert r.status_code == 200
    data = r.json()
    assert data["price_paise"] == 75000
    assert data["city"] == "Delhi"


def test_delete_listing(client, seller):
    _, headers = seller
    lid = create(client, seller)["listing_id"]
    r = client.delete(f"/api/v1/listings/{lid}", headers=headers)
    assert r.status_code == 204
    r2 = client.get(f"/api/v1/listings/{lid}")
    assert r2.status_code == 404


def test_add_photo(client, seller):
    _, headers = seller
    lid = create(client, seller)["listing_id"]
    r = client.post(
        f"/api/v1/listings/{lid}/photos",
        json={"url": "https://cdn.example.com/img1.jpg"},
        headers=headers,
    )
    assert r.status_code == 201
    assert r.json()["url"] == "https://cdn.example.com/img1.jpg"


def test_add_photo_max_10(client, seller):
    _, headers = seller
    lid = create(client, seller)["listing_id"]
    for i in range(10):
        client.post(
            f"/api/v1/listings/{lid}/photos",
            json={"url": f"https://cdn.example.com/{i}.jpg"},
            headers=headers,
        )
    r = client.post(
        f"/api/v1/listings/{lid}/photos",
        json={"url": "https://cdn.example.com/11.jpg"},
        headers=headers,
    )
    assert r.status_code == 400


def test_seller_listings(client, seller):
    seller_id, _ = seller
    create(client, seller)
    create(client, seller, title="Yoga for Beginners", category="fitness")
    r = client.get(f"/api/v1/listings/seller/{seller_id}")  # public read
    assert r.status_code == 200
    assert len(r.json()["listings"]) == 2


def test_search_by_keyword(client, seller):
    create(client, seller)
    create(client, seller, title="Yoga Sessions", category="fitness",
           description="Sun salutations and breathing.")
    r = client.get("/api/v1/listings/search?keyword=yoga")
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) == 1
    assert "Yoga" in results[0]["title"]


def test_search_by_category(client, seller):
    create(client, seller)
    create(client, seller, title="Yoga", category="fitness")
    r = client.get("/api/v1/listings/search?category=cooking")
    assert r.status_code == 200
    assert all(l["category"] == "cooking" for l in r.json()["results"])


def test_search_by_price_range(client, seller):
    create(client, seller)  # 50000 paise
    create(client, seller, price_paise=200000)  # 2000 INR
    r = client.get("/api/v1/listings/search?max_price_paise=60000")
    assert r.status_code == 200
    assert all(l["price_paise"] <= 60000 for l in r.json()["results"])


def test_search_by_city(client, seller):
    create(client, seller)  # Mumbai
    create(client, seller, city="Delhi")
    r = client.get("/api/v1/listings/search?city=Mumbai")
    assert r.status_code == 200
    assert all(l["city"] == "Mumbai" for l in r.json()["results"])
