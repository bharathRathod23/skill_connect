# Architecture

> Source: Context Wizard. `repo-derived` from directory layout +
> manifest-declared entry points. Higher-level abstractions need
> `human-confirmed` provenance.

## Component Map

Three-sided platform (PRD §4.1) — implementation not yet started; no source tree exists:

- **Seller App / Web** — listing creation, calendar management, KYC submission, booking fulfilment, analytics.
- **Buyer App / Web (PWA primary)** — discovery, search and filter, booking, payment, in-app chat, ratings/reviews.
- **Admin Dashboard** — operations, trust & safety, dispute resolution, content moderation, analytics.

PRD §6.3 anticipates microservices for independent scaling, calling out **search, booking, payment, and messaging** as the initial split.

## Module Boundaries

_(needs-more-evidence)_

## Data Flow

_(needs-more-evidence)_

## External Integrations

Planned external integrations from the PRD (none implemented yet):

- **Razorpay** — payments (UPI, cards, net banking) and payment fraud detection (PRD §5.4, §10).
- **UIDAI / DigiLocker** — Aadhaar-based KYC for seller identity verification (PRD §5.1, §6.2).
- **AuthBridge / IDfy (or equivalent)** — optional third-party background verification badge (PRD §5.1).
- **SMS gateway** — OTP login, booking confirmations and reminders, post-session summaries (PRD §5.1, §5.5).
- **Push notification provider** — booking confirmations, reminders, chat (PRD §5.5).
- **Object storage / CDN** — portfolio media (≤10 photos and ≤2-min videos per listing) and static asset delivery (PRD §5.2, §6.3).
- **Geolocation / maps** — distance-sorted seller discovery on map view (PRD §5.2, P1).

Concrete vendors for non-Razorpay/UIDAI integrations are not yet locked in.

## Provenance

See `context-manifest.yaml`.
