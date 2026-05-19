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

vision://strategic-scope#skill-listing-discovery — Strategic Scope item (2): Skill Listing & Discovery from the finalized SkillConnect Product Vision.

## Feature Description

SkillConnect sellers publish rich, category-tagged service listings (title, description, duration, price, location type, portfolio of photos/short videos) and buyers discover them through keyword search, filters (city/area, price, rating, availability, language), geolocation-based map view, and personalised recommendations — enabling buyers to find, vet, and shortlist a trusted skilled individual for a fixed-duration session in minutes.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a skilled seller (e.g., home chef, fitness trainer, beautician, music teacher) who has completed onboarding, I want to publish a structured listing describing my skill, category, price, duration, location type, and portfolio, so I can be discovered by buyers searching for that service.
- When I am a buyer who needs a specific skill-based session (e.g., a cooking session for a dinner party, weekly music lessons for my child), I want to search and filter sellers by keyword, category, city/area, price, rating, availability, and language, so I can quickly shortlist a trusted seller to book.
- When I am a buyer in a Tier 2/3 city with limited time, I want to see verified nearby sellers sorted by distance on a map and receive personalised recommendations, so I can choose a local, well-rated provider with minimal effort.

### User Flow

Seller Listing Creation (PRD §5.2 and §7.1):
1. Seller (already onboarded) opens 'Create Listing' and selects a skill category and sub-skill from the predefined taxonomy (Cooking, Fitness, Beauty & Salon, Music & Dance, Academic Tutoring, Photography, Craft & Hobby, Other).
2. Seller fills listing details: title, description, duration options, price, and location type (at buyer's home / seller's location / online).
3. Seller uploads portfolio: up to 10 photos or 2-minute video clips as work samples. AI content moderation scans each upload before going live. Decision: auto-block with seller-initiated appeal to a human reviewer within 72 hours (option B). AI is not final; Trust & Safety team owns false-positive review. Seller is notified by push/SMS with appeal instructions.
4. Seller previews the listing exactly as buyers will see it.
5. Seller publishes — listing becomes searchable and indexed.

Buyer Discovery (PRD §7.2):
1. Buyer opens app/web and searches by keyword or browses a category.
2. Buyer applies filters (city/area, price range, duration, rating, availability, language) and may switch to map view to see nearby sellers sorted by distance.
3. Buyer opens a listing to view portfolio, reviews, ratings, trust badges, and seller profile.
4. Buyer shortlists and proceeds to Booking & Scheduling.

## Specific User Persona

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Working professional with disposable income; pain: cannot find trusted home chefs through existing apps; motivation: convenience and quality of a restaurant-level experience at home, without restaurant prices.

Seller side (the users who create the listings being discovered):
- Priya (34, Nashik, Maharashtra) — South Indian & Maharashtrian home chef; moderate tech comfort; pain: has no way to find customers beyond word-of-mouth; motivation: earn supplementary income (currently a homemaker) by listing 2-hour cooking sessions at ~INR 1,000/session (PRD §3.2 S1).
- Arjun (27, Bengaluru, Karnataka) — fitness/yoga trainer; high tech comfort; pain: spends too much time on WhatsApp scheduling clients; motivation: build clientele beyond his gym and earn between regular sessions via 1-hour training sessions at INR 500–800 (PRD §3.2 S2).
- Fatima (29, Lucknow, Uttar Pradesh) — hair, skin, bridal make-up professional; low-moderate tech comfort, prefers voice-based interfaces; pain: no trusted channel, safety concerns for home visits; motivation: expand her home-visit service beyond existing clients via discoverable INR 600–2,000 sessions (PRD §3.2 S3).

## Success Metrics

1. Sellers with at least 1 active listing — baseline 0, target 25,000+, window 12 months post-launch. Ladder-up: feeds the Vision supporting metric 'Active Sellers (≥1 completed booking) — target 10,000, 6 months post-launch' by ensuring sufficient supply of discoverable listings.
2. Search-to-booking Conversion Rate — baseline unknown (to be measured at launch), target >25%, window 12 months post-launch. Ladder-up: directly equals the Vision supporting metric 'Booking Conversion Rate — target >25%, 12 months post-launch'; better search/filter quality drives higher conversion.
3. Monthly Active Users on discovery surfaces — baseline 0, target 30,000+, window 12 months post-launch. Ladder-up: drives the demand funnel whose completed sessions roll up to the Vision North-Star Metric 'Completed Booking Sessions — target 50,000, 12 months post-launch'.

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.2 Skill Listing & Discovery and the listing-relevant items of §5.7 Trust & Safety:
- Create a Listing — seller creates a service listing: title, description, skill category, duration options, price, location type (at buyer's home / seller's location / online). [P0]
- Category Taxonomy — predefined categories: Cooking, Fitness, Beauty & Salon, Music & Dance, Academic Tutoring, Photography, Craft & Hobby, Other. [P0]
- Search & Filters — search by keyword, category, city/area, price range, duration, rating, availability, language. [P0]
- Portfolio / Gallery — sellers upload up to 10 photos or 2-minute video clips as work samples. [P0]
- Geolocation-Based Discovery — show nearby sellers sorted by distance on map view. [P1]
- Listing Preview — sellers can preview how their listing looks to buyers before publishing. [P1]
- AI-Powered Recommendations — personalised listing recommendations surfaced as a clearly labelled 'Recommended for you' row/section beside (not inside) the deterministic search results feed, leaving search ranking order untouched. [P2]
- Content Moderation on listing media — all listing photos and portfolio uploads scanned by AI for inappropriate content before going live (PRD §5.7). [P0]
- Rating display on listings — average rating and total review count shown prominently on listing cards and search results (PRD §5.6). [P0]

### Out of Scope

- International / non-India listings and discovery — Vision Non-Goal #1 restricts v1.0 to India-only.
- Physical-product bundles attached to a listing (e.g., chef-supplied ingredients sold as a paid add-on) — Vision Non-Goal #3 and PRD §11 open question deferred out of v1.
- Live video-consultation-only listings for remote skills — Vision Non-Goal #4 defers remote video skills to Phase 4.
- Long-term employment / staffing listings — Vision Non-Goal #2 limits the platform to fixed-duration sessions only.
- Group-booking session listings as a discoverable attribute — PRD §5.3 marks Group Bookings as P2; not part of v1 listing/discovery.
- Featured Listing Boost / paid placement — covered separately under Revenue Features (PRD §5.8 [P1]); out of scope for core listing/discovery.
- Seller Analytics on listings (views, conversion, earnings dashboards) — covered under Revenue Features for Pro subscribers (PRD §5.8 [P1]).
- Regional-language listing UI beyond English + Hindi at launch — Tamil, Telugu, Kannada, Marathi deferred to v1.2 per PRD §4.2.
- AI recommendations as autonomous re-ranking of the deterministic search/filter feed — recommendations are shown only as a separate labelled 'Recommended for you' surface; the search result order is never altered by the recommendation engine.

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Performance (PRD §6.1):
- Search results must load in < 1.5 seconds for up to 100 results.
- App launch time < 2 seconds on a mid-range Android device on 4G.

Security & Compliance (PRD §6.2):
- All listing and portfolio data encrypted in transit (TLS 1.3) and at rest (AES-256).
- DPDP Act 2023 compliant — explicit consent for data collection, right to erasure, data minimisation across all listing/profile data.
- OWASP Top 10 vulnerability mitigations implemented before launch.

Content & UX (PRD §5.7, §6.4):
- All listing photos and portfolio uploads must be AI-scanned for inappropriate content before going live.
- WCAG 2.1 AA accessibility compliance for web and mobile; minimum 16sp font on mobile; high-contrast mode.
- Voice search support in Hindi and English at MVP for low-literacy users.

Scalability (PRD §6.3):
- Search service must be independently scalable under a microservices architecture; platform must handle 10,000 concurrent users at launch and scale to 100,000 by end of Year 1.
- Portfolio static assets delivered via CDN for fast load times on 3G/4G across Tier 2 and Tier 3 cities.

Localisation (PRD §4.2):
- Listing UI supports English + Hindi at launch; Tamil, Telugu, Kannada, Marathi by v1.2.

### Dependencies

- Onboarding & Identity Verification feature — sellers must have completed onboarding (and Aadhaar KYC for the Identity Verification blue-tick badge displayed on listings) before publishing discoverable listings.
- AI content moderation provider — image and short-video scanning for inappropriate content on listing/portfolio uploads (PRD §5.7).
- CDN — fast delivery of listing portfolio images and 2-minute video clips across Tier 2/3 cities on 3G/4G (PRD §6.3).
- Geolocation / Maps provider — powers the geolocation-based discovery map view and distance-sorted nearby-seller results (PRD §5.2, P1).
- Search infrastructure — keyword + filter + ranking layer meeting the sub-1.5s response budget on up to 100 results (PRD §6.1).
- Ratings & Reviews feature — supplies the average-rating and review-count signals shown on listings and search results (PRD §5.6).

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
- **title**: Seller creates and publishes a cooking listing with portfolio
- **preconditions**: Seller Priya (userId=seller-001) has completed onboarding and Aadhaar KYC (kyc_status=verified); seller is logged in; AI content moderation service is reachable and returns "approved" for test images.
- **mock_inputs**: skill_category="Cooking", sub_skill="South Indian", title="Authentic South Indian Home Cooking Session", description="2-hour personalized cooking session for 2–6 people", duration=120, price_inr=1000, location_type="buyer_home"; portfolio: 3 JPG images (each <5MB, sandbox-approved content).
- **expected_outputs**: Listing created with status="active"; listing appears in search results for keyword "home chef Nashik"; portfolio images displayed; Identity Verification blue-tick badge shown on listing card.
- **assertion**: GET /api/v1/listings?keyword=home+chef&city=Nashik returns HTTP 200 with at least one listing where `{"seller_id": "seller-001", "status": "active", "badge": "identity_verified"}` and portfolio_image_count=3.

### Scenario TS-002

- **id**: TS-002
- **title**: Buyer searches for a home chef by keyword and applies price and rating filters
- **preconditions**: At least 5 active cooking listings exist in Hyderabad with varying prices (INR 500–2000) and ratings (3.0–5.0); buyer Rohan (userId=buyer-001) is logged in.
- **mock_inputs**: keyword="home chef", city="Hyderabad", filters={price_max_inr: 1500, min_rating: 4.0, availability_date: "2026-06-01"}.
- **expected_outputs**: Search results return only listings where price_inr ≤ 1500 AND avg_rating ≥ 4.0 AND seller_available on 2026-06-01; results load within 1.5 seconds; at least 1 listing returned.
- **assertion**: GET /api/v1/search?keyword=home+chef&city=Hyderabad&price_max=1500&min_rating=4.0&date=2026-06-01 returns HTTP 200 in <1500ms with all returned listings satisfying price_inr ≤ 1500 AND avg_rating ≥ 4.0.

### Scenario TS-003

- **id**: TS-003
- **title**: Buyer uses geolocation map view to find nearest verified fitness trainer
- **preconditions**: Buyer Rohan (userId=buyer-001) has granted location permission; at least 3 active fitness listings exist within 10 km of coordinates lat=17.385, lon=78.486 (Hyderabad); geolocation/maps provider is available in sandbox mode.
- **mock_inputs**: user_lat=17.385, user_lon=78.486, view_mode="map", category="Fitness".
- **expected_outputs**: Map view renders with seller pins within 10 km radius sorted by ascending distance; each pin shows seller name, avg_rating, and price; tapping a pin opens the listing detail page.
- **assertion**: GET /api/v1/search?lat=17.385&lon=78.486&category=Fitness&view=map returns HTTP 200 with at least 1 seller where distance_km ≤ 10, and results are ordered by distance_km ascending (first result has the smallest distance_km value).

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
