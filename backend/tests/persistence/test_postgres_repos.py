"""
Contract tests for the Postgres-backed repos of listings, bookings,
payments, chat, reviews, trust, and revenue — same behavioral contract the
InMemory* implementations satisfy, against the dockerized test DB.
"""
import uuid

import pytest

from skillconnect.booking.models import BookingStatus, SessionLocation
from skillconnect.booking.postgres_repo import PostgresAvailabilityRepo, PostgresBookingRepo
from skillconnect.chat.postgres_repo import PostgresChatRepo
from skillconnect.listings.models import ListingStatus, LocationType, SkillCategory
from skillconnect.listings.postgres_repo import PostgresListingRepo
from skillconnect.onboarding.postgres_repo import PostgresUserRepo
from skillconnect.payments.models import PaymentMethod, PaymentStatus, RefundStatus
from skillconnect.payments.postgres_repo import PostgresPaymentRepo
from skillconnect.reviews.postgres_repo import PostgresReviewRepo
from skillconnect.revenue.models import FREE_LISTING_LIMIT, SubscriptionTier
from skillconnect.revenue.postgres_repo import PostgresRevenueRepo
from skillconnect.trust.models import DisputeStatus, ReportReason, StrikeReason
from skillconnect.trust.postgres_repo import PostgresTrustRepo


@pytest.fixture
def seller_id(clean_tables):
    """Listings FK requires a real users row."""
    return PostgresUserRepo(clean_tables).create("+919876500100", role="seller").id


def make_listing(engine, seller_id, **overrides):
    kwargs = dict(
        seller_id=seller_id,
        title="Yoga for Beginners",
        description="Morning yoga at your home.",
        category=SkillCategory.fitness,
        duration_minutes=60,
        price_paise=80000,
        location_type=LocationType.buyer_home,
        city="Pune",
        languages=["English", "Hindi"],
    )
    kwargs.update(overrides)
    return PostgresListingRepo(engine).create(**kwargs)


# ── listings ───────────────────────────────────────────────────────────────────

class TestListings:
    def test_create_get_roundtrip(self, clean_tables, seller_id):
        repo = PostgresListingRepo(clean_tables)
        listing = make_listing(clean_tables, seller_id)
        fetched = repo.get_by_id(listing.id)
        assert fetched.title == "Yoga for Beginners"
        assert fetched.category == SkillCategory.fitness
        assert fetched.languages == ["English", "Hindi"]
        assert fetched.status == ListingStatus.active

    def test_update_and_soft_delete(self, clean_tables, seller_id):
        repo = PostgresListingRepo(clean_tables)
        listing = make_listing(clean_tables, seller_id)
        updated = repo.update(listing.id, title="Power Yoga", price_paise=90000)
        assert updated.title == "Power Yoga"
        assert updated.price_paise == 90000

        assert repo.delete(listing.id) is True
        assert repo.get_by_id(listing.id) is None  # soft-deleted is invisible
        assert repo.list_by_seller(seller_id) == []

    def test_photos_capped_at_ten(self, clean_tables, seller_id):
        repo = PostgresListingRepo(clean_tables)
        listing = make_listing(clean_tables, seller_id)
        for i in range(10):
            assert repo.add_photo(listing.id, f"https://cdn/img{i}.jpg", i) is not None
        assert repo.add_photo(listing.id, "https://cdn/img11.jpg", 11) is None
        assert len(repo.get_by_id(listing.id).photos) == 10

    def test_search_filters(self, clean_tables, seller_id):
        repo = PostgresListingRepo(clean_tables)
        make_listing(clean_tables, seller_id, title="Yoga", city="Pune", price_paise=50000)
        make_listing(
            clean_tables, seller_id,
            title="Guitar Lessons", description="Learn acoustic guitar basics.",
            category=SkillCategory.music_dance,
            city="Mumbai", price_paise=150000,
        )
        assert len(repo.search(keyword="yoga")) == 1
        assert len(repo.search(category=SkillCategory.music_dance)) == 1
        assert len(repo.search(city="pune")) == 1  # case-insensitive
        assert len(repo.search(max_price_paise=60000)) == 1
        assert len(repo.search()) == 2

    def test_update_rating(self, clean_tables, seller_id):
        repo = PostgresListingRepo(clean_tables)
        listing = make_listing(clean_tables, seller_id)
        repo.update_rating(listing.id, 4.5, 12)
        fetched = repo.get_by_id(listing.id)
        assert fetched.avg_rating == 4.5
        assert fetched.review_count == 12


# ── bookings + availability ────────────────────────────────────────────────────

class TestBookings:
    def _create(self, engine, instant=True):
        return PostgresBookingRepo(engine).create(
            listing_id=str(uuid.uuid4()),
            buyer_id=str(uuid.uuid4()),
            seller_id=str(uuid.uuid4()),
            slot_date="2026-09-15",
            slot_time="10:00",
            duration_minutes=60,
            price_paise=80000,
            session_location=SessionLocation.buyer_home,
            instant=instant,
            notes="Bring a mat.",
        )

    def test_instant_booking_confirmed(self, clean_tables):
        booking = self._create(clean_tables, instant=True)
        assert booking.status == BookingStatus.confirmed
        fetched = PostgresBookingRepo(clean_tables).get_by_id(booking.id)
        assert fetched.slot_date == "2026-09-15"
        assert fetched.slot_time == "10:00"

    def test_non_instant_pending_then_status_transitions(self, clean_tables):
        repo = PostgresBookingRepo(clean_tables)
        booking = self._create(clean_tables, instant=False)
        assert booking.status == BookingStatus.pending_approval
        assert repo.update_status(booking.id, BookingStatus.confirmed).status == BookingStatus.confirmed
        cancelled = repo.cancel(booking.id, "change of plans", booking.buyer_id)
        assert cancelled.status == BookingStatus.cancelled
        assert cancelled.cancellation_reason == "change of plans"

    def test_list_by_user_matches_buyer_and_seller(self, clean_tables):
        repo = PostgresBookingRepo(clean_tables)
        booking = self._create(clean_tables)
        assert len(repo.list_by_user(booking.buyer_id)) == 1
        assert len(repo.list_by_user(booking.seller_id)) == 1
        assert repo.list_by_user(str(uuid.uuid4())) == []

    def test_availability_slots_and_blocking(self, clean_tables):
        repo = PostgresAvailabilityRepo(clean_tables)
        sid = str(uuid.uuid4())
        repo.set_slots(sid, [{"weekday": 1, "start_time": "09:00", "end_time": "12:00"}])
        # 2026-09-15 is a Tuesday (weekday=1)
        assert repo.is_slot_available(sid, "2026-09-15", "10:00") is True
        assert repo.is_slot_available(sid, "2026-09-15", "13:00") is False
        repo.block_date(sid, "2026-09-15")
        assert repo.is_slot_available(sid, "2026-09-15", "10:00") is False
        assert repo.get_slots(sid)[0].blocked_dates == ["2026-09-15"]

    def test_set_slots_replaces(self, clean_tables):
        repo = PostgresAvailabilityRepo(clean_tables)
        sid = str(uuid.uuid4())
        repo.set_slots(sid, [{"weekday": 1, "start_time": "09:00", "end_time": "12:00"}])
        repo.set_slots(sid, [{"weekday": 2, "start_time": "14:00", "end_time": "18:00"}])
        slots = repo.get_slots(sid)
        assert len(slots) == 1
        assert slots[0].weekday == 2


# ── payments ───────────────────────────────────────────────────────────────────

class TestPayments:
    def _create(self, engine):
        return PostgresPaymentRepo(engine).create(
            booking_id="booking-101",
            buyer_id="buyer-001",
            seller_id="seller-001",
            amount_paise=100000,
            method=PaymentMethod.upi,
            gateway_ref="order_TEST123",
        )

    def test_create_computes_commission_split(self, clean_tables):
        payment = self._create(clean_tables)
        assert payment.platform_commission_paise == 12000  # 12%
        assert payment.seller_payout_paise == 88000
        assert payment.status == PaymentStatus.initiated

    def test_lookups(self, clean_tables):
        repo = PostgresPaymentRepo(clean_tables)
        payment = self._create(clean_tables)
        assert repo.get_by_id(payment.id).id == payment.id
        assert repo.get_by_booking("booking-101").id == payment.id
        assert repo.get_by_gateway_ref("order_TEST123").id == payment.id
        assert repo.get_by_id("missing") is None

    def test_status_refund_invoice_updates(self, clean_tables):
        repo = PostgresPaymentRepo(clean_tables)
        payment = self._create(clean_tables)
        assert repo.update_status(payment.id, PaymentStatus.held_in_escrow).status == PaymentStatus.held_in_escrow
        assert repo.set_refund_status(payment.id, RefundStatus.processed).refund_status == RefundStatus.processed
        assert repo.set_invoice(payment.id, "INV-2026-0001").gst_invoice_number == "INV-2026-0001"


# ── chat ───────────────────────────────────────────────────────────────────────

class TestChat:
    def test_messages_ordered_and_phone_masked(self, clean_tables):
        repo = PostgresChatRepo(clean_tables)
        repo.add_message("booking-1", "buyer-1", "See you at 10")
        repo.add_message("booking-1", "seller-1", "Call me on 9876543210")
        messages = repo.get_messages("booking-1")
        assert len(messages) == 2
        assert messages[0].text == "See you at 10"
        assert "9876543210" not in messages[1].text
        assert "[PHONE MASKED]" in messages[1].text
        assert repo.get_messages("other-booking") == []


# ── reviews ────────────────────────────────────────────────────────────────────

class TestReviews:
    def _create(self, engine, rating=5, listing="listing-1"):
        return PostgresReviewRepo(engine).create(
            booking_id=str(uuid.uuid4()),
            listing_id=listing,
            reviewer_id="buyer-1",
            reviewee_id="seller-1",
            rating=rating,
            text="Great session!",
        )

    def test_create_and_lookups(self, clean_tables):
        repo = PostgresReviewRepo(clean_tables)
        review = self._create(clean_tables)
        assert repo.get_by_listing("listing-1")[0].id == review.id
        assert repo.get_by_booking(review.booking_id)[0].id == review.id

    def test_rating_bounds_enforced(self, clean_tables):
        with pytest.raises(ValueError):
            self._create(clean_tables, rating=6)

    def test_flag_excludes_from_average(self, clean_tables):
        repo = PostgresReviewRepo(clean_tables)
        self._create(clean_tables, rating=5)
        bad = self._create(clean_tables, rating=1)
        assert repo.get_listing_avg("listing-1") == (3.0, 2)
        repo.flag(bad.id)
        assert repo.get_listing_avg("listing-1") == (5.0, 1)


# ── trust ──────────────────────────────────────────────────────────────────────

class TestTrust:
    def test_report_roundtrip(self, clean_tables):
        repo = PostgresTrustRepo(clean_tables)
        report = repo.file_report("buyer-1", "seller-9", ReportReason.safety_concern, "details")
        assert report.reason == ReportReason.safety_concern

    def test_third_strike_suspends(self, clean_tables):
        repo = PostgresTrustRepo(clean_tables)
        s1 = repo.add_strike("user-9", StrikeReason.policy_violation, "")
        s2 = repo.add_strike("user-9", StrikeReason.policy_violation, "")
        s3 = repo.add_strike("user-9", StrikeReason.safety_violation, "third")
        assert s1.suspended is False
        assert s2.suspended is False
        assert s3.suspended is True
        assert len(repo.get_strikes("user-9")) == 3

    def test_dispute_lifecycle(self, clean_tables):
        repo = PostgresTrustRepo(clean_tables)
        dispute = repo.create_dispute("booking-1", "buyer-1", "No-show", ["https://e/1.jpg"])
        assert dispute.status == DisputeStatus.open
        assert dispute.evidence_urls == ["https://e/1.jpg"]
        resolved = repo.resolve_dispute(dispute.id, DisputeStatus.resolved_buyer, "refund issued")
        assert resolved.status == DisputeStatus.resolved_buyer
        assert repo.get_dispute(dispute.id).resolution_note == "refund issued"


# ── revenue ────────────────────────────────────────────────────────────────────

class TestRevenue:
    def test_get_or_create_free_subscription(self, clean_tables):
        repo = PostgresRevenueRepo(clean_tables)
        sid = str(uuid.uuid4())
        sub = repo.get_subscription(sid)
        assert sub.tier == SubscriptionTier.free
        assert repo.get_subscription(sid).id == sub.id  # idempotent

    def test_free_tier_listing_limit(self, clean_tables):
        repo = PostgresRevenueRepo(clean_tables)
        sid = str(uuid.uuid4())
        for _ in range(FREE_LISTING_LIMIT):
            assert repo.can_create_listing(sid) is True
            repo.increment_listing_count(sid)
        assert repo.can_create_listing(sid) is False
        repo.decrement_listing_count(sid)
        assert repo.can_create_listing(sid) is True

    def test_pro_upgrade_lifts_limit(self, clean_tables):
        repo = PostgresRevenueRepo(clean_tables)
        sid = str(uuid.uuid4())
        for _ in range(FREE_LISTING_LIMIT):
            repo.increment_listing_count(sid)
        sub = repo.upgrade_to_pro(sid)
        assert sub.tier == SubscriptionTier.pro
        assert sub.started_at != ""
        assert sub.expires_at != ""
        assert repo.can_create_listing(sid) is True


# ── cross-module durability ────────────────────────────────────────────────────

def test_durability_across_repo_instances(clean_tables, seller_id):
    """Every module's data outlives the repo object that wrote it."""
    listing = make_listing(clean_tables, seller_id)
    PostgresChatRepo(clean_tables).add_message("b1", "u1", "hello")
    PostgresTrustRepo(clean_tables).add_strike("u1", StrikeReason.policy_violation, "")

    assert PostgresListingRepo(clean_tables).get_by_id(listing.id) is not None
    assert len(PostgresChatRepo(clean_tables).get_messages("b1")) == 1
    assert len(PostgresTrustRepo(clean_tables).get_strikes("u1")) == 1
