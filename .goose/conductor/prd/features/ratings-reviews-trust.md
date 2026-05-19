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

vision://strategic-scope#ratings-reviews-trust — Strategic Scope item (6): Ratings, Reviews & Trust from the finalized SkillConnect Product Vision.

## Feature Description

<!--
REQUIRED. One sentence. "Populated" means: a single declarative sentence
that names (a) what this feature does, (b) for whom (drawn from the
Vision persona, narrowed if needed), and (c) the user-visible outcome.
Avoid implementation language ("uses Postgres", "via webhook").
-->

After each completed session, buyers and sellers submit two-way star ratings and written/photo reviews that are moderated and published to build a transparent trust layer; sellers earn verification badges (Aadhaar KYC, background check); an in-app SOS button and dispute resolution flow protect both parties during and after sessions — making SkillConnect a platform where trust is earned, visible, and enforced.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a buyer who has completed a session, I want to rate and review the seller (star rating + text + optional photo), so other buyers can make informed hiring decisions and sellers are incentivised to maintain quality.
- When I am a seller who has completed a session, I want to rate and review the buyer, so problematic buyers can be flagged and I can build a two-way reputation.
- When I am a buyer looking at a seller's listing, I want to see verified ratings, written reviews, and trust badges (Aadhaar KYC, background check), so I can make a confident booking decision.
- When I am a buyer or seller who feels unsafe during or after a session, I want to trigger an SOS alert or raise a dispute, so the platform can intervene and protect me.

### User Flow

Post-Session Rating & Review Flow (PRD §5.6):
1. 30 minutes after session end, buyer and seller each receive a push notification with a deep-link to the rate-and-review screen.
2. Buyer submits: 1–5 star rating, written review (10–500 characters), optional photo (up to 3MB, AI-moderated before publish).
3. Seller submits: 1–5 star rating and written review of the buyer.
4. Both reviews enter a moderation queue: AI pre-moderation scans for prohibited content; human Trust & Safety reviewer approves or rejects within 24 hours.
5. Approved reviews are published to the seller's public profile; seller's average rating updates in real-time.
6. Rejected reviews notify the submitting party with a reason; they may revise once within 48 hours.

Trust Badges (PRD §5.7):
- Identity Verification Badge (blue tick) — displayed when seller has cleared Aadhaar KYC (set by Feature 1 Onboarding).
- Background Check Badge — displayed when seller has cleared third-party background verification (AuthBridge/IDfy).

SOS & Dispute Resolution (PRD §5.7):
1. Buyer or seller taps the in-app SOS button during an active session; platform Trust & Safety team is notified within 60 seconds with the booking ID, session location, and party identities.
2. Either party may raise a dispute from the booking detail view within 7 days of session completion.
3. Trust & Safety team reviews dispute evidence (chat history, reviews, payment records) and issues a decision within 3 business days.
4. Dispute outcomes: refund to buyer, payout to seller, account suspension, or no action.

## Specific User Persona

<!--
REQUIRED. "Populated" means: either (a) an explicit reference to the
Vision's target persona unchanged, or (b) a narrowed persona that
inherits from the Vision target user and names the additional
qualifications. Either way, the five-element grounding (name, role,
situation, pain, motivation) must remain satisfied.
-->

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Pain: cannot vet strangers through existing apps; motivation: verified ratings and trust badges give him the confidence to invite a skilled stranger into his home.

Seller side:
- Priya (34, Nashik, Maharashtra) — home chef; motivation: build a strong public rating over time to attract more bookings and justify premium pricing.
- Fatima (29, Lucknow, Uttar Pradesh) — beauty professional; pain: safety concerns for home visits to unknown buyers; motivation: SOS button and two-way reviews mean she can also flag problematic buyers.
- Arjun (27, Bengaluru, Karnataka) — fitness trainer; motivation: background check badge differentiates him from unverified competitors on the platform.

## Success Metrics

<!--
REQUIRED. Metric-Capture detector applies. "Populated" means: 1–3
feature-level metrics, each with name + baseline + target + time window,
AND an explicit ladder-up statement describing how each feature metric
contributes to a Vision metric. A feature metric with no ladder-up
linkage to a Vision metric is not populated.
-->

1. App Store Rating — baseline unknown — to be measured at launch (first 90 days post-launch establishes the baseline), target >4.3/5, window 12 months post-launch. Ladder-up: directly equals the Vision supporting metric 'App Store Rating — target >4.3/5, 12 months post-launch'; a transparent, well-moderated review system is the primary driver of platform trust and store ratings.
2. Review Submission Rate (% of completed bookings where buyer submits a review) — baseline unknown — to be measured at launch, target >70%, window 12 months post-launch. Ladder-up: high review coverage makes seller profiles more trustworthy, increasing Booking Conversion Rate (Vision supporting metric >25%) and ultimately Completed Booking Sessions (Vision North-Star).
3. SOS Response Time — baseline unknown — to be measured at launch, target <60 seconds from SOS trigger to Trust & Safety acknowledgement, window 12 months post-launch. Ladder-up: fast safety response reduces risk of serious incidents, protecting seller supply and App Store Rating (Vision supporting metric).

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.6 Ratings, Reviews & Trust and §5.7 Trust & Safety:
- Buyer-to-Seller Rating & Review — 1–5 star rating, written review (10–500 characters), optional photo (up to 3MB). [P0]
- Seller-to-Buyer Rating & Review — 1–5 star rating and written review of the buyer. [P0]
- Review Moderation Queue — AI pre-moderation + human Trust & Safety review within 24 hours; reviewer can approve, reject with reason, or escalate. [P0]
- Seller Public Rating Display — average star rating and total review count shown on listing cards and seller profile. [P0]
- Identity Verification Badge (blue tick) — shown on seller profile after Aadhaar KYC cleared (set by Feature 1; displayed by this feature). [P0]
- Background Check Badge — shown on seller profile after third-party background check cleared. [P1]
- In-App SOS Button — one-tap SOS during an active session notifies Trust & Safety within 60 seconds with booking ID and session context. [P0]
- Dispute Resolution Flow — either party may raise a dispute within 7 days of session completion; Trust & Safety decides within 3 business days. [P0]
- Review Revision — submitting party may revise a rejected review once within 48 hours. [P1]

### Out of Scope

- Anonymous / unverified reviews — all reviews are linked to a verified buyer account (Onboarding KYC); anonymous reviews are not permitted.
- Real-time review visible to the reviewed party before platform moderation — reviews are held in the moderation queue and not shown to the reviewed party until approved.
- In-platform arbitration payment adjudication — disputed payment amounts are adjudicated by Trust & Safety but the actual money movement is executed by Feature 4 Payments & Escrow.
- SkillConnect Academy or seller certification badges — deferred to Phase 4 (Vision Non-Goal #5); trust layer in v1 is KYC + background check only.
- International / cross-border trust verification — Vision Non-Goal #1 restricts v1.0 to India-only.
- AI-generated fake review detection beyond pre-moderation — advanced NLP-based fake review clustering deferred to v1.2.
- Public buyer reputation score visible to all sellers — buyer ratings collected but not shown publicly in v1 (only to sellers who have completed a booking with that buyer).

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Moderation SLA (PRD §5.6 + §5.7):
- Review moderation: AI pre-moderation result within 60 seconds of submission; human review decision within 24 hours.
- SOS alert: Trust & Safety notification within 60 seconds of SOS trigger.
- Dispute resolution: decision issued within 3 business days of dispute submission.

Content Policy (PRD §5.7):
- Reviews must not contain: personal phone numbers, addresses, hate speech, defamatory content, or prohibited commercial solicitation.
- Review photos AI-scanned for inappropriate content before moderation queue entry.

Privacy (DPDP Act 2023):
- Reviewer identity (name, booking reference) stored linked to review; right to erasure applies after 12 months if no active dispute.
- Buyer-to-seller and seller-to-buyer ratings are never shown to the other party before submission to prevent retaliatory manipulation.

Fairness:
- Both parties submit their review independently in a blind fashion — neither can see the other's rating before submitting their own.
- Platform must not algorithmically suppress verified negative reviews.

Security (PRD §6.2):
- All review and moderation data encrypted in transit (TLS 1.3) and at rest (AES-256).
- OWASP Top 10 mitigations on review submission endpoints.

### Dependencies

- Booking & Scheduling feature (Feature 3) — review flow is triggered by session completion event; SOS is active only during a booking with status=active.
- In-App Messaging & Notifications feature (Feature 5) — post-session summary notification deep-links to rate-and-review screen; dispute resolution communications sent via in-app messaging.
- Payments & Escrow feature (Feature 4) — dispute resolution outcomes that involve refunds are executed by Feature 4; Trust & Safety decides, Payments executes.
- Onboarding & Identity Verification feature (Feature 1) — Identity Verification Badge status (Aadhaar KYC cleared) and Background Check Badge status are set by Feature 1 and displayed by this feature.
- AI content moderation provider — review photo moderation before queue entry (shared service with Features 2 and 5).
- AuthBridge / IDfy — background check verification status consumed for Background Check Badge display [P1].
- Trust & Safety team staffing — human reviewers needed for the 24-hour moderation SLA and 3-business-day dispute resolution SLA.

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
- **title**: Buyer submits post-session rating and review of seller (4 stars, 120-char text, 1 photo) and review is published after moderation
- **preconditions**:
  - Booking B-1001 exists between buyer U-buyer-01 (Aadhaar KYC-verified) and seller U-seller-01 with status="completed" at time T_complete.
  - Wall-clock time is T_complete + 30 minutes; the buyer's post-session push notification with deep-link to the rate-and-review screen has fired and the screen is open.
  - No prior review exists from U-buyer-01 for booking B-1001.
  - Seller U-seller-01 currently has 4 published reviews with ratings [5, 4, 5, 5] (current average 4.75).
- **mock_inputs**:
  - HTTP request: `POST /reviews` with body `{ "booking_id": "B-1001", "submitter_user_id": "U-buyer-01", "reviewee_user_id": "U-seller-01", "star_rating": 4, "written_review": "Priya cooked a wonderful North-Indian thali for our family dinner. The food was fresh and arrived on time.", "photo": <JPG, 2.1 MB, 1024x768> }` (written_review length = 113 chars, within 10–500).
  - AI pre-moderation service stub returns `{ "verdict": "approved" }` within 10 seconds.
  - Human moderator stub approves the queued review at T_submit + 6 hours (within the 24-hour SLA).
- **expected_outputs**:
  - `POST /reviews` returns HTTP 201 with `{ review_id: <uuid>, status: "pending_moderation" }`.
  - Review row persisted: `submitter=U-buyer-01, reviewee=U-seller-01, booking_id=B-1001, rating=4, text=<above>, photo_url=<stored>, status="pending_moderation"`.
  - After AI verdict, `status` transitions to `"queued_for_human_review"`.
  - After human approval, `status` transitions to `"published"`; seller U-seller-01's `average_rating` recomputes to (5+4+5+5+4)/5 = 4.60; review appears in `GET /sellers/U-seller-01/reviews`.
  - Buyer is NOT shown the seller's review of the buyer before the buyer's own submission (blind submission, per Constraints).
- **assertion**:
  - `SELECT status FROM reviews WHERE id = <review_id>` equals `"published"` no later than 24 hours after the AI-approval timestamp.
  - `SELECT rating FROM reviews WHERE id = <review_id>` equals exactly `4`.
  - `GET /sellers/U-seller-01/reviews` response contains exactly one review object whose `id` equals `<review_id>`.
  - `GET /sellers/U-seller-01/profile.average_rating` equals `4.60` (to 2 decimal places).

### Scenario TS-002

- **id**: TS-002
- **title**: Seller submits post-session rating and review of buyer (5 stars, 80-char text); review is published but visible only to sellers who have completed a booking with that buyer
- **preconditions**:
  - Booking B-1001 (same booking as TS-001) exists with status="completed".
  - Seller U-seller-01's post-session deep-link notification has fired; the rate-and-review screen is open.
  - No prior review exists from U-seller-01 for booking B-1001.
  - Buyer U-buyer-01 has no public reputation page (out-of-scope per Scope Boundaries).
- **mock_inputs**:
  - HTTP request: `POST /reviews` with body `{ "booking_id": "B-1001", "submitter_user_id": "U-seller-01", "reviewee_user_id": "U-buyer-01", "star_rating": 5, "written_review": "Rohan was punctual, polite, and the kitchen was clean — a pleasure to cook for." }` (length = 79 chars).
  - AI pre-moderation stub returns `"approved"`.
  - Human moderator stub approves at T_submit + 4 hours (within 24h SLA).
  - A second seller U-seller-99 who has NEVER booked with U-buyer-01 attempts `GET /buyers/U-buyer-01/reviews`.
- **expected_outputs**:
  - `POST /reviews` returns HTTP 201 with `status: "pending_moderation"`.
  - After moderation, review status is `"published"`; review row stored with `submitter=U-seller-01, reviewee=U-buyer-01, rating=5`.
  - `GET /buyers/U-buyer-01/reviews` authenticated as U-seller-01 returns a list containing the published review.
  - `GET /buyers/U-buyer-01/reviews` authenticated as U-seller-99 returns an empty list (or HTTP 403) — buyer reputation is not visible to sellers who have not transacted with that buyer.
  - `GET /buyers/U-buyer-01/reviews` unauthenticated returns HTTP 401.
- **assertion**:
  - `SELECT status FROM reviews WHERE id = <review_id> AND submitter = "U-seller-01"` equals `"published"` within 24 hours of submission.
  - `SELECT rating FROM reviews WHERE id = <review_id>` equals exactly `5`.
  - `GET /buyers/U-buyer-01/reviews` as U-seller-01 returns HTTP 200 with `len(response.reviews) >= 1` and `response.reviews[0].id == <review_id>`.
  - `GET /buyers/U-buyer-01/reviews` as U-seller-99 returns either HTTP 403 OR HTTP 200 with `len(response.reviews) == 0`.
  - `GET /buyers/U-buyer-01/reviews` unauthenticated returns HTTP 401.

### Scenario TS-003

- **id**: TS-003
- **title**: Buyer views a seller's listing and observes average rating, total review count, Identity Verification Badge, and Background Check Badge
- **preconditions**:
  - Seller U-seller-02 has exactly 12 published reviews with ratings [5,5,4,5,5,4,5,3,5,5,4,5] (sum = 55, computed average = 4.58 to 2 decimal places).
  - Seller U-seller-02's Aadhaar KYC status (set by Feature 1 Onboarding) = `"verified"`.
  - Seller U-seller-02's third-party background check status (set by Feature 1, provider = AuthBridge) = `"cleared"`.
  - Buyer U-buyer-02 is authenticated and navigates to seller U-seller-02's profile.
- **mock_inputs**:
  - HTTP request: `GET /sellers/U-seller-02/profile` from authenticated buyer client U-buyer-02.
- **expected_outputs**:
  - HTTP 200 response containing: `average_rating: 4.58`, `review_count: 12`, `badges: ["identity_verified", "background_check_cleared"]`.
  - UI renders the seller profile header with `"4.58 ★ (12 reviews)"` text.
  - UI renders two badge components adjacent to the seller's name: blue-tick Identity Verification Badge (test-id `badge-identity-verified`) and Background Check Badge (test-id `badge-background-check`).
- **assertion**:
  - `response.average_rating == 4.58` (exact match to 2 decimal places).
  - `response.review_count == 12` (exact integer match).
  - `response.badges` contains both string values `"identity_verified"` AND `"background_check_cleared"`.
  - Component/DOM test asserts: element with test-id `badge-identity-verified` is present AND visible; element with test-id `badge-background-check` is present AND visible.
  - Header text element contains the exact substring `"4.58"` and the exact substring `"(12 reviews)"`.

### Scenario TS-004

- **id**: TS-004
- **title**: Buyer triggers in-app SOS during an active session; Trust & Safety acknowledges within 60 seconds
- **preconditions**:
  - Booking B-2001 between buyer U-buyer-03 and seller U-seller-03 has `status = "in_session"`, `session_location = { lat: 17.4239, lng: 78.4738 }` (Hyderabad).
  - Buyer U-buyer-03 is on the active-session screen with the SOS button visible.
  - Trust & Safety on-call dispatch queue is empty; a Trust & Safety acknowledgement-handler stub is registered to acknowledge incoming SOS events immediately.
  - No prior SOS event exists for booking B-2001.
- **mock_inputs**:
  - User action: tap the in-app SOS button at wall-clock time T0.
  - Resulting HTTP request: `POST /sos` with body `{ "booking_id": "B-2001", "triggered_by": "U-buyer-03", "triggered_at": "<T0 ISO-8601>", "session_location": { "lat": 17.4239, "lng": 78.4738 } }`.
- **expected_outputs**:
  - `POST /sos` returns HTTP 202 immediately with `{ sos_event_id: <uuid>, status: "open" }`.
  - Row inserted into `sos_events` with the booking_id, triggered_by, triggered_at, session_location, and `status = "open"`.
  - Trust & Safety dispatch stub receives exactly one notification payload containing `booking_id = "B-2001"`, both party user IDs (`U-buyer-03`, `U-seller-03`), and the session_location coordinates.
  - The dispatch stub writes an acknowledgement at T_ack; `sos_events.status` transitions to `"acknowledged"` and `acknowledged_at = T_ack` is persisted.
- **assertion**:
  - `(T_ack - T0) <= 60 seconds` (scenario fails otherwise).
  - `SELECT status FROM sos_events WHERE id = <sos_event_id>` equals `"open"` immediately after the POST and equals `"acknowledged"` after T_ack.
  - The Trust & Safety dispatch mock recorded exactly ONE notification for `sos_event_id = <sos_event_id>`, and that notification's payload contains all three required fields: `booking_id == "B-2001"`, `triggered_by == "U-buyer-03"`, AND `seller_id == "U-seller-03"`, AND a `session_location` object with `lat == 17.4239` and `lng == 78.4738`.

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

