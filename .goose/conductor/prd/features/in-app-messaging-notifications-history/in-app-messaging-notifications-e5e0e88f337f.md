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

vision://strategic-scope#in-app-messaging-notifications — Strategic Scope item (5): In-App Messaging & Notifications from the finalized SkillConnect Product Vision.

## Feature Description

<!--
REQUIRED. One sentence. "Populated" means: a single declarative sentence
that names (a) what this feature does, (b) for whom (drawn from the
Vision persona, narrowed if needed), and (c) the user-visible outcome.
Avoid implementation language ("uses Postgres", "via webhook").
-->

Buyers and sellers communicate through a masked in-app chat (protecting personal phone numbers) with support for text, images, and voice notes, while the platform sends automated push and SMS reminders for booking events, session countdowns, and post-session summaries — keeping both parties coordinated without exposing personal contact details.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a buyer who has a confirmed booking, I want to message the seller in-app (text, photo, voice note) to discuss session details (e.g., menu preferences, location pin), so I can coordinate without sharing my personal phone number.
- When I am a seller preparing for a session, I want to receive booking-triggered notifications and chat messages from the buyer, so I know exactly what to prepare without using WhatsApp or personal SMS.
- When a booking event occurs (confirmation, reminder, cancellation, post-session), I want to receive a timely push + SMS notification with the relevant details, so I stay informed even when the app is not open.

### User Flow

In-App Chat (PRD §5.5):
1. Buyer and seller are connected in a chat thread automatically created on booking confirmation.
2. Either party can send: text messages (up to 1,000 characters), photos (up to 5MB), or voice notes (up to 60 seconds).
3. Phone numbers and personal contact details are masked — the chat interface never displays either party's phone number.
4. Media moderation: uploaded images in chat are scanned by AI for inappropriate content before delivery.
5. Chat history is accessible to both parties from the booking detail view; retained for 12 months post-session.

Automated Notifications (PRD §5.5):
1. Booking Confirmed: push + SMS to both buyer and seller immediately on confirmation.
2. 24-Hour Reminder: push + SMS to buyer and seller 24 hours before session start.
3. 1-Hour Reminder: push to buyer and seller 1 hour before session start.
4. Session Completed: push to both parties triggering the ratings flow.
5. Booking Cancelled: push + SMS to both parties with refund amount (if any).
6. Post-Session Summary: automated push + in-app message to buyer 30 minutes after session end time summarising: session date, seller name, total paid, and a link to rate and review.

Notification Preferences:
- Users can opt out of SMS reminders in settings (push notifications cannot be fully disabled for booking-critical events).

## Specific User Persona

<!--
REQUIRED. "Populated" means: either (a) an explicit reference to the
Vision's target persona unchanged, or (b) a narrowed persona that
inherits from the Vision target user and names the additional
qualifications. Either way, the five-element grounding (name, role,
situation, pain, motivation) must remain satisfied.
-->

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Pain: does not want to share his personal mobile number with a stranger (the seller) before building trust; motivation: WhatsApp-like chat experience without exposing contact details.

Seller side:
- Arjun (27, Bengaluru, Karnataka) — fitness trainer; situation: manages multiple clients via WhatsApp currently; pain: personal number exposed to all clients; motivation: centralised in-app messaging to replace WhatsApp chaos.
- Fatima (29, Lucknow, Uttar Pradesh) — beauty professional; situation: safety concern about home-visit clients having her personal number; pain: no safe way to coordinate location details; motivation: masked chat that keeps her personal contact private until she trusts the buyer.

## Success Metrics

<!--
REQUIRED. Metric-Capture detector applies. "Populated" means: 1–3
feature-level metrics, each with name + baseline + target + time window,
AND an explicit ladder-up statement describing how each feature metric
contributes to a Vision metric. A feature metric with no ladder-up
linkage to a Vision metric is not populated.
-->

1. In-App Message Send Rate (% of confirmed bookings with at least 1 in-app chat message) — baseline unknown — to be measured at launch (first 30 days post-launch establishes the baseline), target >60%, window 12 months post-launch. Ladder-up: higher message engagement indicates better buyer-seller coordination, reducing no-shows and cancellations, which increases Completed Booking Sessions (Vision North-Star).
2. Booking Reminder Delivery Rate (push + SMS reminders delivered / reminders scheduled) — baseline unknown — to be measured at launch, target >99%, window 12 months post-launch. Ladder-up: reliable reminders reduce no-shows, directly increasing Completed Booking Sessions (Vision North-Star) and App Store Rating (Vision supporting metric >4.3/5).
3. App Store Rating (indirect) — baseline unknown, target >4.3/5, window 12 months post-launch. Ladder-up: directly equals the Vision supporting metric 'App Store Rating — target >4.3/5'; reliable notifications and masked chat are key drivers of trust-based ratings.

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.5 In-App Messaging & Communication:
- Masked Buyer-Seller Chat — text, image (up to 5MB), and voice note (up to 60 seconds) messages within a booking-scoped thread; neither party's phone number is visible. [P0]
- Booking Event Notifications — push + SMS for: booking confirmed, 24-hour reminder, 1-hour reminder, booking cancelled, session completed. [P0]
- Post-Session Summary Notification — automated push + in-app message to buyer 30 minutes after session end with session details and rate/review link. [P0]
- Media Moderation in Chat — AI content scan on images uploaded in chat before delivery. [P0]
- Chat History Retention — chat history accessible to both parties from booking detail; retained for 12 months post-session. [P0]
- Notification Preferences — users can opt out of SMS reminders (push for booking-critical events cannot be disabled). [P1]
- Read Receipts — show sender when message has been delivered and read. [P1]

### Out of Scope

- Group / multi-party chat (e.g., multiple buyers in a group booking chatting together) — not in PRD §5.5 v1 scope; group bookings themselves are [P2].
- Live video / audio calls in-app — Vision Non-Goal #4 defers remote video skills to Phase 4; voice notes only, no real-time audio/video calls.
- Direct messaging between users outside of a confirmed booking context — chat threads are booking-scoped only; no general social messaging.
- Seller broadcast messages / promotions to all buyers — not in PRD §5.5 v1 scope; promotional features deferred to Revenue Features (PRD §5.8).
- Email notifications — v1 uses push + SMS only; email channel deferred to v1.2.
- Third-party chat integration (e.g., WhatsApp Business API) — SkillConnect builds its own in-app chat; no external messaging platform integration in v1.

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Privacy & Safety (PRD §5.5 and §5.7):
- Neither buyer's nor seller's personal phone number may ever appear in the chat UI, message metadata, or notification payload — masking is non-negotiable and must be enforced at the API layer.
- Chat history accessible only to the two booking parties + Trust & Safety team (for moderation/dispute resolution); no third-party access.

Performance (PRD §6.1):
- Messages must be delivered within 2 seconds under normal network conditions.
- Push notifications must fire within 30 seconds of the triggering event.

Compliance (PRD §6.2):
- DPDP Act 2023: explicit consent for message data retention; right to erasure within 12 months of session end.
- Media uploads in chat processed and moderated before delivery; no client-side unmoderated media relay.

Scalability (PRD §6.3):
- Chat service must support 10,000 concurrent active threads at launch and scale to 100,000 by end of Year 1.

Accessibility (PRD §6.4):
- Chat UI must meet WCAG 2.1 AA; voice notes serve as an accessibility channel for low-literacy users (Fatima persona).

### Dependencies

- Booking & Scheduling feature (Feature 3) — chat threads and notification triggers are created on booking confirmation; cancellation and completion events trigger corresponding notifications.
- SMS gateway — delivery of push-independent booking-event and reminder SMS messages.
- Push notification service (FCM / APNs) — in-app push notifications for booking events and reminders.
- AI content moderation provider — image scanning in chat before delivery (shared with Skill Listing & Discovery feature's portfolio moderation).
- Ratings & Reviews feature (Feature 6) — post-session summary notification deep-links into the rate-and-review flow.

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
- **title**: Buyer sends in-app text message and image to seller; personal phone numbers remain masked
- **preconditions**: Confirmed booking (bookingId=booking-201) exists for buyer Rohan (buyerId=buyer-001, phone=+91-9988776655) and seller Arjun (sellerId=seller-002, phone=+91-9876543210); a chat thread (threadId=thread-201) was automatically created on booking confirmation; AI content moderation service returns "approved" for test image.
- **mock_inputs**: POST /api/v1/messages with body `{"thread_id": "thread-201", "sender_id": "buyer-001", "type": "text", "content": "Please confirm the session location for tomorrow"}`. Then POST /api/v1/messages with body `{"thread_id": "thread-201", "sender_id": "buyer-001", "type": "image", "file": "<5MB JPG sandbox image>"}`.
- **expected_outputs**: Text message delivered to seller's chat thread within 2 seconds; image delivered after AI moderation scan (approved); neither message contains or reveals the phone numbers +91-9988776655 or +91-9876543210 in any API response field; seller receives push notification "New message from Rohan" within 30 seconds.
- **assertion**: GET /api/v1/messages?thread_id=thread-201 returns HTTP 200 with 2 message records; all response fields in both records contain no occurrence of "9988776655" or "9876543210" (verified by string search on the full JSON response); seller device receives push notification within 30 seconds of message delivery.

### Scenario TS-002

- **id**: TS-002
- **title**: Booking confirmed push + SMS notification delivered to both buyer and seller within 30 seconds
- **preconditions**: Booking (bookingId=booking-202) transitions to status="confirmed" at system time 2026-07-01T09:00:00+05:30; buyer Rohan (buyerId=buyer-001, phone=+91-9988776655) and seller Priya (sellerId=seller-001, phone=+91-9876543210) both have push tokens registered; SMS gateway sandbox is reachable.
- **mock_inputs**: System event booking.confirmed fires for booking-202 at 2026-07-01T09:00:00+05:30.
- **expected_outputs**: Push notification "Booking Confirmed" delivered to buyer-001's device within 30 seconds; push notification "New Booking" delivered to seller-001's device within 30 seconds; SMS sent to +91-9988776655 with message containing booking date and seller name; SMS sent to +91-9876543210 with message containing booking date and buyer name.
- **assertion**: Notification log for booking-202 contains 2 push records (one per party) with delivered_at within 30 seconds of 2026-07-01T09:00:00+05:30 and status="delivered"; SMS gateway sandbox log shows 2 outbound SMS records for phone numbers 9988776655 and 9876543210, both with status="sent"; GET /api/v1/notifications?booking_id=booking-202&event=booking_confirmed returns 4 records (2 push + 2 SMS) each with status="delivered" or "sent".

### Scenario TS-003

- **id**: TS-003
- **title**: Post-session summary notification fires exactly 30 minutes after session end time
- **preconditions**: Booking (bookingId=booking-203) has status="completed" with session_end_time=2026-07-10T13:00:00+05:30; buyer Rohan (buyerId=buyer-001) has push token registered; system scheduler is running; Ratings & Reviews deep-link URL is "/rate-review/booking-203".
- **mock_inputs**: System clock advances to 2026-07-10T13:30:00+05:30; post-session summary scheduler job runs for booking-203.
- **expected_outputs**: Push notification sent to buyer-001 at 2026-07-10T13:30:00+05:30 (±60 seconds); notification body contains: session date (2026-07-10), seller name (Priya), total amount paid (INR 1000), and a deep-link to "/rate-review/booking-203"; in-app message also created in thread-203 with the same summary content.
- **assertion**: GET /api/v1/notifications?booking_id=booking-203&event=post_session_summary returns HTTP 200 with exactly 1 push record where fired_at is between 2026-07-10T13:29:00+05:30 and 2026-07-10T13:31:00+05:30 and payload contains "rate-review/booking-203"; GET /api/v1/messages?thread_id=thread-203&type=system returns 1 summary message with seller_name="Priya", amount_inr=1000, and deep_link="/rate-review/booking-203".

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
