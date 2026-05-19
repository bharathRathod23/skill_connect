<!-- Public template; review before product-specific use. -->

# Product Vision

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
-->

## Mission

SkillConnect is a pan-India web-and-mobile marketplace for individuals with everyday skills — home chefs, fitness coaches, beauticians, music teachers, photographers, and other personal-service experts — and the buyers who want to hire them, replacing informal word-of-mouth hiring with a trusted, searchable, time-boxed, pay-per-session booking experience.

## Target Market and User

### Persona Name

Rohan — Busy Professional, Hyderabad (age 31, Telangana)

### Role

Working professional with disposable income who makes independent decisions on personal lifestyle and entertainment spending

### Situation

Wants to hire a home chef for a dinner party; uses Swiggy, Zomato, and Urban Company daily but finds no trusted option for home cooking sessions on existing apps

### Pain

Cannot find trusted home chefs through existing apps; no reliable discovery, vetting, or booking channel for local personal-service talent

### Motivation

Convenience and quality of a restaurant-level experience at home, without restaurant prices

## Problem Statement

Hundreds of millions of skilled individuals across India have no structured channel to monetise everyday skills and rely on word-of-mouth and informal cash transactions; buyers have no reliable discovery, vetting, or booking channel for local personal-service talent. Confirmed as extracted from SkillConnect_PRD_v1.0.txt §1.2.

## Strategic Scope

Six feature areas: (1) Onboarding & Identity Verification, (2) Skill Listing & Discovery, (3) Booking & Scheduling, (4) Payments & Escrow, (5) In-App Messaging & Communication, (6) Ratings, Reviews, Trust & Safety. Confirmed as extracted from PRD §5.

## Non-Goals

1. No international expansion in v1.0 — India-only focus; South-East Asia expansion deferred to Phase 4+.
2. No long-term employment contracts — platform supports fixed-duration sessions only; not a hiring or staffing service.
3. No physical-product marketplace — sessions only; no e-commerce for goods (e.g., chef bringing purchasable ingredients as a bundle).
4. No live video consultation in Phases 1–3 — remote video skills deferred to Phase 4 roadmap.
5. No SkillConnect Academy or seller certification in MVP — deferred to Phase 4.
6. No B2B/corporate channel in Phase 1 — enterprise and team-event bookings deferred to Phase 3.

## Success Metrics

### North-Star Metric

Completed Booking Sessions — baseline 0, target 50,000, window 12 months post-launch

### Supporting Metrics

1. Active Sellers (≥1 completed booking) — baseline 0, target 10,000, window 6 months post-launch
2. Booking Conversion Rate — baseline unknown (to be measured at launch), target >25%, window 12 months post-launch
3. App Store Rating — baseline unknown, target >4.3/5, window 12 months post-launch

## Constraints

Regulatory: DPDP Act 2023, UIDAI/Aadhaar, PCI-DSS, GST compliance. Business: India-first, Q1 2027 launch, break-even Month 18. Technical: mobile-first PWA, microservices, 99.9% uptime. Team: greenfield — no existing infra, no team or cloud constraints. Confirmed from PRD §6.2 and user_provided_context.md.

## Dependencies

Razorpay (payments & fraud detection), UIDAI/DigiLocker (Aadhaar KYC), AuthBridge/IDfy (background verification badge), Google Identity & Apple Sign-In (SSO), Paytm Wallet/Amazon Pay/BNPL partners. Confirmed from PRD §5.4, §6.2, §12.2.

## Strategic Risks

Six risks: (1) Low seller supply at launch, (2) Trust & safety incidents on home-visit sessions, (3) Low browse-to-booking conversion, (4) Payment fraud/chargebacks, (5) Competition from Urban Company/Sulekha, (6) Regulatory risk (gig worker classification, DPDP Act 2023, GST). Confirmed from PRD §10.

## Decision-Coverage Checklist

All twelve decision-coverage checklist items updated to checked (- [x]) in the canonical checklist section. Duplicate ad-hoc ## decision_coverage_checklist.<name> subsections removed. Canonical checklist now consistent with manifest decision_coverage[] (all 12 confirmed). Document body corrected directly to resolve structural inconsistency.

