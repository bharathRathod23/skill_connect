# Spec — Onboarding & Identity Verification

- **track_id**: onboarding-identity-verification_20260519
- **type**: feature
- **feature_id**: onboarding-identity-verification
- **source_prd**: .goose/conductor/prd/features/onboarding-identity-verification.md
- **frozen_at**: 2026-05-19T04:47:01Z

## Goal

Deliver SkillConnect's day-one registration surface: passwordless mobile-OTP
sign-up with role selection (seller / buyer), seller and buyer profile
creation, Aadhaar-based KYC via DigiLocker for sellers, an optional
third-party background-check badge, and an Identity Verification (blue-tick)
badge issued on cleared seller profiles. The feature must allow both sides
of the marketplace to register and accumulate the trust signals required
before any booking or payments flow can run against the account.

## In Scope

From PRD §5.1 and §5.7:

- Phone OTP login for India mobile numbers (P0).
- Google and Apple SSO (P1).
- Role selection at sign-up with later toggle (P0).
- Seller profile: name, photo, bio, city/area, skill categories, years of
  experience, languages spoken (P0).
- Buyer profile: name, photo, location, saved addresses, payment-method
  references (P0).
- Aadhaar KYC via DigiLocker; blue-tick Identity Verification badge issued on
  pass (P0).
- Optional third-party (AuthBridge/IDfy) Background Check Badge (P1).

## Out of Scope

- SkillConnect Academy / seller certification (Phase 4 deferred).
- Proprietary in-house background-verification product (white-labeled vendor
  only in v1).
- International (non-India) onboarding (Vision Non-Goal #1).
- Long-term employment / staffing onboarding flows (Vision Non-Goal #2).
- The downstream Skill Listing, Booking, Payments, and Messaging features
  (separate tracks); this track stops at "profile exists and is verified".

## Acceptance Criteria

Each criterion is independently testable. Criteria are numbered AC-001…AC-012
and are referenced by plan task Evidence lines.

- **AC-001** — Seller phone OTP + Aadhaar KYC happy path (TS-001):
  starting with no account for `+91-9876543210`, a seller can complete OTP
  verification, fill profile (name, photo, city, bio, skills, experience,
  languages), and pass Aadhaar KYC against the DigiLocker sandbox with
  Aadhaar `1234-5678-9012`. After completion,
  `GET /api/v1/seller/{userId}/profile` returns HTTP 200 with JSON containing
  `"kyc_status": "verified"` and `"badge": "identity_verified"`, and the
  rendered profile page shows the blue-tick badge icon.
- **AC-002** — Buyer phone OTP happy path (TS-002): starting with no account
  for `+91-9988776655`, a buyer can complete OTP verification with sandbox
  OTP `654321` and submit profile (`name: "Rohan"`, `location: "Hyderabad"`).
  After completion, `GET /api/v1/buyer/{userId}/profile` returns HTTP 200
  with JSON containing `"name": "Rohan"`, `"location": "Hyderabad"`,
  `"role": "buyer"`, and empty `saved_addresses` and `payment_methods` lists.
- **AC-003** — Google SSO buyer registration (TS-003): with a valid sandbox
  Google OAuth token for `test-user@gmail.com` and no existing account,
  `POST /api/v1/auth/google` with role `buyer` returns HTTP 201 with body
  containing `"user_id": "<uuid>"`, `"role": "buyer"`,
  `"auth_method": "google_sso"`. No OTP step is invoked in this path.
- **AC-004** — Role selection persists and is togglable: at sign-up the user
  selects one of `seller` / `buyer`; the value is stored on the account and
  returned by the profile API; a later `PATCH` to flip the role updates the
  stored value and surfaces the alternate profile schema on subsequent reads.
- **AC-005** — Seller profile field set is enforced: profile-create rejects
  (HTTP 422) any submission missing one of name, photo URL/asset id, city,
  bio, at least one skill category, years-of-experience, or at least one
  language. Acceptance: a parametrized test covers each missing-field case.
- **AC-006** — Buyer profile field set is enforced: profile-create accepts
  the minimum buyer fields (name, location) and stores `saved_addresses` and
  `payment_methods` as empty lists by default; subsequent
  `POST /api/v1/buyer/{userId}/addresses` and `…/payment-methods` calls
  append entries and the GET reflects them.
- **AC-007** — Blue-tick badge gating: `badge: "identity_verified"` is
  present on a seller profile **iff** the seller's Aadhaar KYC record is in
  status `verified`. A seller in `pending` or `failed` KYC state has no
  `identity_verified` badge in the API response or UI.
- **AC-008** — Background Check Badge (P1) surface exists: a seller can
  initiate a third-party background check via
  `POST /api/v1/seller/{userId}/background-check`; the API returns a vendor
  reference id and the badge field `background_checked` becomes `true` once
  the vendor webhook posts a success callback. The flow does **not** block
  Aadhaar-KYC completion.
- **AC-009** — Apple SSO parity with Google (P1):
  `POST /api/v1/auth/apple` with a valid sandbox Apple identity token and
  role `buyer` returns HTTP 201 with `"auth_method": "apple_sso"`.
- **AC-010** — Aadhaar-handling compliance: after KYC completion no row,
  log line, or cache entry contains the raw 12-digit Aadhaar number; an
  immutable consent audit row records (user_id, purpose, timestamp,
  consent_version) per DPDP Act 2023. Acceptance is enforced by an
  automated grep over storage + log fixtures plus a unit test on the
  consent-log writer.
- **AC-011** — Encryption + OWASP gate: integration test verifies the
  onboarding endpoints reject non-TLS-1.3 connections in the test rig;
  CI runs an OWASP Top-10 dependency-and-route scan against the onboarding
  service and the build fails on any High-severity finding.
- **AC-012** — Accessibility gate: an automated axe-core run against the
  onboarding flow's React web screens reports zero WCAG 2.1 AA
  violations; rendered text on web screens meets the 16px minimum (a
  styleguide-validated rule).

## Non-Goals (Deferred to Other Tracks)

- Skill listing CRUD and weekly availability calendar (separate
  Skill-Listing-Discovery track).
- First-listing "go live" notification side effect (covered by
  In-App-Messaging-Notifications track).
- Payment-method tokenisation backend (Payments-Escrow track owns
  tokenisation; this track stores opaque references only).

## Compliance & Constraints Snapshot

- UIDAI guideline-compliant Aadhaar handling; raw Aadhaar never persisted.
- DPDP Act 2023: explicit consent capture, right-to-erasure endpoint,
  data minimisation.
- TLS 1.3 in transit, AES-256 at rest for profile + KYC data.
- OWASP Top-10 mitigations enforced in CI.
- WCAG 2.1 AA on onboarding React web UI; min 16px web font; high-contrast support.
- Lighthouse CI performance score ≥ 90 on onboarding web flow (Android is future scope).

## External Dependencies

- UIDAI / DigiLocker API (Aadhaar KYC + blue-tick issuance).
- AuthBridge / IDfy (optional background-check badge; P1).
- SMS gateway (OTP delivery).
- Google Identity, Apple Sign In (SSO providers).
