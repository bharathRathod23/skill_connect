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

vision://strategic-scope#onboarding-and-identity-verification — Strategic Scope item (1): Onboarding & Identity Verification from the finalized SkillConnect Product Vision.

## Feature Description

<!--
REQUIRED. One sentence. "Populated" means: a single declarative sentence
that names (a) what this feature does, (b) for whom (drawn from the
Vision persona, narrowed if needed), and (c) the user-visible outcome.
Avoid implementation language ("uses Postgres", "via webhook").
-->

Passwordless mobile-OTP sign-up with role selection (sell a skill / book a service), seller and buyer profile creation, Aadhaar-based KYC via DigiLocker for sellers, optional third-party background verification, and an Identity Verification blue-tick badge issued on cleared seller profiles — enabling both sides of the SkillConnect marketplace to register and gain the trust signals needed to transact.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a skilled individual who wants to start earning on SkillConnect, I want to register, set up my profile and complete Aadhaar KYC, so I can have a verified seller profile that buyers trust enough to book.
- When I am a consumer who wants to hire someone for a personal-service session, I want to register with my phone number and create a buyer profile, so I can discover and book verified sellers.

### User Flow

Seller Onboarding Flow (PRD §7.1):
1. Download app / visit web → Tap 'Sell a Skill'.
2. Enter mobile number → Verify via OTP.
3. Complete profile: name, photo, city, bio.
4. Select skill category and sub-skills.
5. Create first listing: title, description, photos, duration, price, location type.
6. Set weekly availability calendar.
7. Submit Aadhaar for KYC (optional background check).
8. Listing goes live — seller receives first notification.

Buyer Onboarding Flow (PRD §7.2):
1. Open app/web → Tap 'Book a Service'.
2. Enter mobile number → Verify via OTP (or Google/Apple SSO).
3. Complete buyer profile: name, photo, location, saved addresses, payment methods.
4. Proceed to Skill Listing & Discovery.

## Specific User Persona

<!--
REQUIRED. "Populated" means: either (a) an explicit reference to the
Vision's target persona unchanged, or (b) a narrowed persona that
inherits from the Vision target user and names the additional
qualifications. Either way, the five-element grounding (name, role,
situation, pain, motivation) must remain satisfied.
-->

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Working professional with disposable income; pain: cannot find trusted home chefs through existing apps; motivation: convenience and quality of a restaurant-level experience at home, without restaurant prices.

Seller side (additional personas for this feature, as sellers complete the Aadhaar KYC step):
- Priya (34, Nashik, Maharashtra) — home chef; moderate tech comfort; pain: has no way to find customers beyond word-of-mouth.
- Arjun (27, Bengaluru, Karnataka) — fitness trainer & yoga instructor; high tech comfort; pain: spends too much time on WhatsApp scheduling clients.
- Fatima (29, Lucknow, Uttar Pradesh) — hair/skin/bridal make-up professional; low-moderate tech comfort, prefers voice-based interfaces; pain: no trusted channel, safety concerns for home visits.

## Success Metrics

<!--
REQUIRED. Metric-Capture detector applies. "Populated" means: 1–3
feature-level metrics, each with name + baseline + target + time window,
AND an explicit ladder-up statement describing how each feature metric
contributes to a Vision metric. A feature metric with no ladder-up
linkage to a Vision metric is not populated.
-->

1. Registered Sellers — baseline 0, target 25,000+, window 12 months post-launch. Ladder-up: feeds the Vision supporting metric 'Active Sellers (≥1 completed booking) — target 10,000, 6 months post-launch' by supplying the top of the seller-activation funnel.
2. Active Sellers (completed 1+ booking) — baseline 0, target 10,000+, window 12 months post-launch. Ladder-up: directly equals the Vision supporting metric 'Active Sellers (≥1 completed booking)'.
3. Registered Buyers — baseline 0, target 100,000+, window 12 months post-launch. Ladder-up: supplies the demand-side population whose completed bookings roll up to the Vision North-Star Metric 'Completed Booking Sessions — target 50,000, 12 months post-launch'.

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.1 Onboarding & Authentication and §5.7 Trust & Safety:
- Phone OTP Login — passwordless login via SMS OTP for both buyers and sellers (India mobile numbers). [P0]
- Google / Apple SSO — single sign-on via Google and Apple accounts. [P1]
- Role Selection — user selects 'I want to sell a skill' or 'I want to book a service' at sign-up; can toggle later. [P0]
- Seller Profile Creation — name, photo, bio, location (city/area), skill categories, years of experience, languages spoken. [P0]
- KYC Verification — Aadhaar-based identity verification via DigiLocker API for trust badge. [P0]
- Background Check Badge — optional third-party background verification (e.g., AuthBridge); shown as a trust badge. [P1]
- Buyer Profile — name, photo, location, saved addresses, payment methods. [P0]
- Identity Verification Badge — blue tick shown on seller profile after Aadhaar KYC is cleared. [P0]

### Out of Scope

- SkillConnect Academy / seller certification at onboarding — deferred to Phase 4 (Vision Non-Goal #5).
- A proprietary in-house background-verification product — v1 onboarding white-labels AuthBridge / IDfy (PRD §11 open question).
- International / non-India seller and buyer onboarding — Vision Non-Goal #1 restricts v1.0 to India-only.
- Long-term employment/staffing onboarding flows — Vision Non-Goal #2 limits the platform to fixed-duration sessions only.

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Regulatory:
- Aadhaar data handled in compliance with UIDAI guidelines; no Aadhaar numbers stored post-KYC.
- DPDP Act 2023 compliant: explicit consent for data collection, right to erasure, data minimisation for all profile and KYC data.
- All data encrypted in transit (TLS 1.3) and at rest (AES-256).
- OWASP Top 10 vulnerability mitigations implemented before launch.

Accessibility & Localisation:
- WCAG 2.1 AA compliance for onboarding UI; minimum 16sp font on mobile; high-contrast mode.
- Voice search in Hindi and English for low-literacy users (relevant to Fatima persona).

Performance:
- App launch < 2 seconds on mid-range Android on 4G.

### Dependencies

- UIDAI / DigiLocker API — Aadhaar-based identity verification for seller KYC and blue-tick badge issuance.
- AuthBridge / IDfy (or equivalent) — optional third-party background verification provider for the Background Check Badge.
- SMS gateway — delivery of OTPs for passwordless phone login.
- Google Identity and Apple Sign-In — SSO providers for buyer/seller login.

## Test Scenarios

### Scenario TS-001

- **id**: TS-001
- **title**: Seller registers via phone OTP and completes Aadhaar KYC
- **preconditions**: No existing account for mobile number +91-9876543210; DigiLocker API sandbox available; SMS gateway reachable.
- **mock_inputs**: Mobile number +91-9876543210; role selection 'Sell a Skill'; OTP 123456 (sandbox); Aadhaar number 1234-5678-9012 (sandbox DigiLocker).
- **expected_outputs**: Seller account created; profile saved with name/photo/bio/city/skills; Aadhaar KYC status = verified; Identity Verification Badge (blue tick) displayed on seller profile.
- **assertion**: GET /api/v1/seller/{userId}/profile returns `{"kyc_status": "verified", "badge": "identity_verified"}` and the profile page renders the blue-tick badge icon.

### Scenario TS-002

- **id**: TS-002
- **title**: Buyer registers via phone OTP
- **preconditions**: No existing account for mobile number +91-9988776655; SMS gateway reachable.
- **mock_inputs**: Mobile number +91-9988776655; role selection 'Book a Service'; OTP 654321 (sandbox); name 'Rohan'; location 'Hyderabad'.
- **expected_outputs**: Buyer account created; buyer profile saved with name, location, empty saved-addresses and payment-methods lists.
- **assertion**: GET /api/v1/buyer/{userId}/profile returns `{"name": "Rohan", "location": "Hyderabad", "role": "buyer"}` with HTTP 200.

### Scenario TS-003

- **id**: TS-003
- **title**: User registers via Google SSO
- **preconditions**: Valid Google OAuth token for test account test-user@gmail.com; no existing SkillConnect account for this email.
- **mock_inputs**: Google OAuth token (sandbox); role selection 'Book a Service'.
- **expected_outputs**: Buyer account created using Google profile name and email; no OTP prompt shown; buyer profile screen displayed.
- **assertion**: POST /api/v1/auth/google returns HTTP 201 with `{"user_id": "<uuid>", "role": "buyer", "auth_method": "google_sso"}`.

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

