<!-- Public template; review before product-specific use. -->

# Feature PRD

<!--
SECTION-HEADER CONTRACT
- H1 (`#`) is reserved for the document title above. Do NOT introduce another H1.
- Top-level fields use H2 (`## <Field Title>`). Field titles are stable
  identifiers — the evaluator parses them. Do not rename.
- Subfields use H3 (`### <Subfield>`). Same stability rule.
- Required fields contain placeholder markers shaped
  `[MISSING: hint]` / `[CONFLICT: source-a / source-b]` (rendered with
  angle brackets at write time; spelled with square brackets here so the
  finalize-check regex does not treat this comment as a literal unfilled
  marker — see `can_finalize` in conductor_bookkeeper.py).
- HTML comments under each field define what counts as a "populated"
  answer (the resolution criteria the Clarity Gate detectors enforce).
- This template is feature-level. There must be exactly ONE finalized
  Product Vision in the project before this Feature PRD can be finalized.
-->

## Parent Vision Section

<!--
REQUIRED. "Populated" means: a stable section identifier from the
finalized Product Vision (typically a Strategic Scope bullet) that this
feature serves. Format: `vision://strategic-scope#<slug>` or the literal
H2/H3 heading text from the Vision document. The evaluator validates that
the referenced section exists in the project's finalized Vision.
-->

vision://strategic-scope#booking-scheduling — Strategic Scope item (3): Booking & Scheduling from the finalized SkillConnect Product Vision.

## Feature Description

<!--
REQUIRED. One sentence. "Populated" means: a single declarative sentence
that names (a) what this feature does, (b) for whom (drawn from the
Vision persona, narrowed if needed), and (c) the user-visible outcome.
Avoid implementation language ("uses Postgres", "via webhook").
-->

Buyers request or instantly confirm a fixed-duration session with a seller via an availability calendar, and both parties manage the lifecycle — confirm, reschedule, or cancel — through in-app notifications and automated reminders, with support for recurring and group bookings, directly enabling the platform's North-Star metric of Completed Booking Sessions.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a buyer who has shortlisted a seller's listing, I want to see the seller's real-time availability calendar and book a specific time slot (instantly or via request), so I can confirm a fixed-duration session without back-and-forth messages.
- When I am a seller, I want to manage my weekly availability calendar and receive/accept/decline booking requests in-app, so I can control my schedule and avoid double-bookings.
- When I am a buyer or seller who needs to change a confirmed booking, I want to reschedule or cancel with a clear refund/fee policy applied automatically, so both parties are treated fairly.
- When I am a buyer who needs the same session regularly (e.g., weekly yoga), I want to set up a recurring booking series so I do not have to re-book manually each time.

### User Flow

Buyer Booking Flow (PRD §5.3 and §7.3):
1. Buyer opens a seller's listing and taps 'Book Now'.
2. Buyer views the seller's availability calendar and selects a date and time slot.
3. Buyer selects booking type: Instant Booking (confirmed immediately) or Request-to-Book (seller approves within 24 hours).
4. Buyer reviews session details (duration, price, location type) and proceeds to payment.
5. On payment confirmation, booking is created with status=confirmed; both parties receive push + SMS notification.
6. Automated reminders sent 24 hours and 1 hour before the session.

Seller Availability & Management (PRD §5.3):
1. Seller sets weekly recurring availability slots and per-date overrides on their calendar.
2. For Request-to-Book: seller receives in-app notification, reviews request, and accepts or declines within 24 hours.
3. If seller declines or does not respond in 24 hours, booking is auto-cancelled and payment refunded.
4. Seller can reschedule or cancel a confirmed booking subject to the cancellation policy.

Rescheduling & Cancellation:
- Either party may reschedule up to 24 hours before session start; the other party must confirm the new slot.
- Cancellations within 24 hours of session: partial refund per PRD §5.4 cancellation policy.
- Cancellations ≥ 24 hours before session: full refund.

Recurring Bookings [P1]:
1. Buyer selects 'Repeat Weekly' or 'Repeat Bi-weekly' and sets an end date.
2. System creates individual booking records for each occurrence; each can be cancelled independently.

## Specific User Persona

<!--
REQUIRED. "Populated" means: either (a) an explicit reference to the
Vision's target persona unchanged, or (b) a narrowed persona that
inherits from the Vision target user and names the additional
qualifications. Either way, the five-element grounding (name, role,
situation, pain, motivation) must remain satisfied.
-->

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Working professional with disposable income; pain: cannot find trusted home chefs through existing apps; motivation: convenience and quality of a restaurant-level experience at home without restaurant prices. Recurring-booking persona: parent Kavitha (42, Coimbatore) who wants to book weekly music lessons for her child without manual re-booking each week.

Seller side:
- Arjun (27, Bengaluru, Karnataka) — fitness/yoga trainer; high tech comfort; pain: spends too much time on WhatsApp scheduling clients; motivation: automated calendar management so he can focus on training, not admin.
- Priya (34, Nashik, Maharashtra) — home chef; moderate tech comfort; pain: double-booking and last-minute cancellations; motivation: clear schedule management and guaranteed payment via escrow.
- Fatima (29, Lucknow, Uttar Pradesh) — beauty professional; low-moderate tech comfort; motivation: in-app booking so she can plan home visits safely with confirmed slots.

## Success Metrics

<!--
REQUIRED. Metric-Capture detector applies. "Populated" means: 1–3
feature-level metrics, each with name + baseline + target + time window,
AND an explicit ladder-up statement describing how each feature metric
contributes to a Vision metric. A feature metric with no ladder-up
linkage to a Vision metric is not populated.
-->

1. Completed Booking Sessions — baseline 0, target 50,000, window 12 months post-launch. Ladder-up: directly equals the Vision North-Star Metric 'Completed Booking Sessions — target 50,000, 12 months post-launch'.
2. Booking Confirmation Rate (bookings confirmed / booking attempts initiated) — baseline unknown — to be measured at launch (first 30 days post-launch establishes the baseline), target >80%, window 12 months post-launch. Ladder-up: higher confirmation rate drives more completed sessions, feeding the Vision North-Star.
3. Reschedule/Cancel Rate — baseline unknown — to be measured at launch (first 30 days post-launch establishes the baseline), target <15%, window 12 months post-launch. Ladder-up: lower cancellation rate increases completed sessions rolling up to Vision North-Star and improves App Store Rating (Vision supporting metric >4.3/5).

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.3 Booking & Scheduling:
- Seller Availability Calendar — seller sets weekly recurring slots and per-date overrides. [P0]
- Instant Booking — buyer instantly confirms a slot without seller approval. [P0]
- Request-to-Book — buyer requests a slot; seller approves or declines within 24 hours. [P0]
- Booking Lifecycle Management — confirm, reschedule, cancel with automatic refund/fee policy applied. [P0]
- Automated Reminders — push + SMS notifications 24 hours and 1 hour before session. [P0]
- Recurring Bookings — buyer sets up weekly or bi-weekly repeating sessions with an end date; each occurrence cancellable independently. [P1]
- Group Bookings — seller creates a session slot with a maximum participant count; multiple buyers can book into the same slot. [P2]
- Booking Status Dashboard — buyer and seller see all upcoming, past, and cancelled bookings. [P0]
- Cancellation Policy Enforcement — automatic application of full/partial refund rules based on notice period. [P0]

### Out of Scope

- Payment processing and escrow for booked sessions — handled entirely by Feature 4 Payments & Escrow; this feature only triggers the payment flow.
- In-app chat between buyer and seller — handled by Feature 5 In-App Messaging & Notifications.
- Long-term employment / retainer contracts — Vision Non-Goal #2 limits the platform to fixed-duration sessions only.
- Live video / remote session delivery — Vision Non-Goal #4 defers remote video skills to Phase 4.
- Corporate / group event bookings — Vision Non-Goal #6 defers B2B bookings to Phase 3.
- Calendar sync with external providers (Google Calendar, Apple Calendar) — deferred to v1.2 (PRD §11 open question).
- Waitlist management for fully booked slots — not in PRD §5.3 v1 scope.

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Performance (PRD §6.1):
- Booking confirmation (instant booking) must complete end-to-end in < 3 seconds including payment trigger.
- Availability calendar must render within 1.5 seconds for a 30-day view.

Data Integrity:
- No double-bookings: calendar slot reservation must be atomic (optimistic locking or equivalent); concurrent booking attempts for the same slot must result in exactly one success.

Security & Compliance (PRD §6.2):
- All booking data encrypted in transit (TLS 1.3) and at rest (AES-256).
- DPDP Act 2023 compliant: explicit consent for data retention of booking history; right to erasure applies to cancelled booking records after 90 days.

Cancellation Policy (PRD §5.3 + §5.4):
- Full refund for cancellations ≥ 24 hours before session start.
- Partial refund (amount defined by Payments & Escrow feature) for cancellations < 24 hours before session.

Accessibility (PRD §6.4):
- Calendar UI must be accessible to screen readers and meet WCAG 2.1 AA; minimum 16sp touch targets on mobile.

### Dependencies

- Skill Listing & Discovery feature — buyers arrive at booking from a seller listing; listing must be active for a booking to be initiated.
- Payments & Escrow feature — booking confirmation triggers payment capture; cancellation triggers refund logic managed by Payments & Escrow.
- In-App Messaging & Notifications feature — booking events (confirm, reschedule, cancel, reminder) trigger push and SMS notifications managed by Feature 5.
- SMS gateway — delivery of automated reminders 24 hours and 1 hour before session.
- Push notification service — in-app booking event notifications for both buyer and seller.

## Test Scenarios

<!--
REQUIRED per V2 D3 (TDD). This is the SINGLE SOURCE OF TRUTH for what
"working" means for this feature. Plan, Build, and Test all consume this
list:
- Plan derives task decomposition partly from scenario coverage.
- Build writes failing tests against scenarios first (per-task TDD).
- Test stage runs system-level verification against the same scenarios.

"Populated" means: at least one scenario object per primary JTBD above,
each scenario fully specified with all six fields. A scenario missing any
field is not populated. Scenarios must be deterministic — no "should
generally" or "usually" assertions.

Scenario object shape:
- `id`: stable short identifier, e.g., `TS-001`.
- `title`: one-line human-readable name.
- `preconditions`: the system / data state required before the scenario runs.
- `mock_inputs`: concrete inputs (values, payloads, user actions). Be literal.
- `expected_outputs`: the observable result the system must produce.
- `assertion`: the exact check that determines pass/fail.
-->

### Scenario TS-001

- **id**: TS-001
- **title**: Buyer completes an instant booking for a home-chef session
- **preconditions**: Seller Priya (sellerId=seller-001) has an active listing with instant_booking=true; time slot 2026-07-01T11:00:00+05:30 (60 min) is available; buyer Rohan (buyerId=buyer-001) is logged in with a saved payment method; payment sandbox is reachable.
- **mock_inputs**: listing_id="listing-001", selected_date="2026-07-01", selected_time="11:00", booking_type="instant", duration_minutes=120, price_inr=1000.
- **expected_outputs**: Booking record created with status="confirmed"; buyerId and sellerId assigned; payment of INR 1000 captured in escrow; push + SMS notifications sent to both buyer and seller within 30 seconds.
- **assertion**: POST /api/v1/bookings returns HTTP 201 with `{"status": "confirmed", "buyer_id": "buyer-001", "seller_id": "seller-001", "session_date": "2026-07-01T11:00:00+05:30"}`; GET /api/v1/bookings/{booking_id} returns the same booking; seller calendar slot 2026-07-01T11:00 is marked unavailable.

### Scenario TS-002

- **id**: TS-002
- **title**: Buyer submits a request-to-book; seller accepts within 24 hours
- **preconditions**: Seller Arjun (sellerId=seller-002) has a listing with instant_booking=false (request-to-book only); time slot 2026-07-02T07:00:00+05:30 is available; buyer Rohan (buyerId=buyer-001) is logged in; payment sandbox reachable.
- **mock_inputs**: listing_id="listing-002", selected_date="2026-07-02", selected_time="07:00", booking_type="request", duration_minutes=60, price_inr=600. Seller action: seller-002 accepts the request (accept=true) within 2 hours.
- **expected_outputs**: On request: booking record created with status="pending_seller_approval"; buyer receives push notification "Request sent". On seller acceptance: status changes to "confirmed"; payment of INR 600 captured in escrow; both parties receive push + SMS confirmation.
- **assertion**: POST /api/v1/bookings returns HTTP 202 with `{"status": "pending_seller_approval"}`; after seller POST /api/v1/bookings/{id}/accept, GET /api/v1/bookings/{id} returns `{"status": "confirmed"}`; escrow balance for booking = INR 600.

### Scenario TS-003

- **id**: TS-003
- **title**: Buyer cancels a confirmed booking ≥ 24 hours before session — full refund applied
- **preconditions**: Confirmed booking (bookingId=booking-003) exists for session on 2026-07-05T14:00:00+05:30; current time is 2026-07-03T10:00:00+05:30 (>24 hours before session); escrow holds INR 800; buyer Rohan (buyerId=buyer-001) is logged in.
- **mock_inputs**: DELETE /api/v1/bookings/booking-003 with body `{"reason": "change of plans"}`.
- **expected_outputs**: Booking status changes to "cancelled"; full refund of INR 800 initiated to buyer's original payment method; seller notified via push + SMS; seller calendar slot 2026-07-05T14:00 becomes available again.
- **assertion**: DELETE returns HTTP 200 with `{"status": "cancelled", "refund_amount_inr": 800, "refund_status": "initiated"}`; GET /api/v1/bookings/booking-003 returns `{"status": "cancelled"}`; seller availability for 2026-07-05T14:00 = available.

## Decision-Coverage Checklist

<!--
This checklist is the mechanism that prevents AI delegation by omission
at the feature level. Every required decision must be consciously
confronted by the user before the Feature PRD can be finalized. The
Clarity Gate's Decision Coverage Rule rejects finalization if any item
below is unchecked OR carries a provenance tag of `inferred_pending_user`.

Provenance tags (per V2 C2):
- `user_provided` — the user authored the answer.
- `ai_drafted_user_approved` — AI proposed wording, user explicitly approved it.
- `extracted_with_user_confirmation` — AI extracted the answer from a user-
  supplied source doc and the user confirmed the extraction.
- `inferred_pending_user` — AI inferred without user confirmation; NOT a
  valid finalization tag for required fields.
-->

- [x] **Parent Vision Section**: A valid finalized-Vision section identifier has been recorded and confirmed. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Feature Description**: A one-sentence description has been authored or confirmed. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **User Flow and Jobs-to-be-Done**: At least one primary JTBD plus a 3–10-step flow has been authored or confirmed. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Specific User Persona**: The persona is either an unchanged reference to the Vision target user or a narrowed persona with the five-element grounding restated. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Success Metrics**: 1–3 feature-level metrics with baseline + target + time window AND an explicit ladder-up statement to a Vision metric have been authored or confirmed. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Scope Boundaries**: Both an "In Scope" list and a non-empty "Out of Scope" list have been authored or confirmed. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Constraints and Dependencies**: Feature-specific constraints and dependencies have been authored, or each empty category carries an explicit "none" rationale. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Test Scenarios**: At least one fully specified scenario per primary JTBD has been authored or confirmed; every scenario contains all six fields and is deterministic. (Required provenance tag: user_provided | ai_drafted_user_approved | extracted_with_user_confirmation.)
- [x] **Test Scenarios are sufficient for "done"**: The user has explicitly confirmed that if every scenario passes, the feature is functionally complete from the user's perspective. (Required provenance tag: user_provided.)
- [x] **No silent re-scoping of the Vision**: The user has confirmed this Feature PRD does not implicitly expand or contradict the Parent Vision Section, OR the Vision has been updated to reflect the change. (Required provenance tag: user_provided.)
- [x] **Plan / Build / Test handshake acknowledged**: The user has acknowledged that Plan will consume Test Scenarios for task decomposition, Build will write failing tests against the scenarios (TDD), and Test will use the scenarios as the system-level acceptance set. (Required provenance tag: user_provided.)
