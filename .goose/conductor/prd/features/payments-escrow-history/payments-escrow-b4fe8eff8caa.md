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

vision://strategic-scope#payments-escrow — Strategic Scope item (4): Payments & Escrow from the finalized SkillConnect Product Vision.

## Feature Description

<!--
REQUIRED. One sentence. "Populated" means: a single declarative sentence
that names (a) what this feature does, (b) for whom (drawn from the
Vision persona, narrowed if needed), and (c) the user-visible outcome.
Avoid implementation language ("uses Postgres", "via webhook").
-->

Buyers pay for sessions via UPI, card, net-banking, wallet, or BNPL through Razorpay; funds are held in escrow until session completion, then automatically released to the seller minus the platform commission, with GST-compliant invoicing generated for every transaction and a policy-driven refund flow for cancellations — enabling secure, trusted financial transactions between buyers and sellers.

## User Flow and Jobs-to-be-Done

<!--
REQUIRED. "Populated" means: at least one primary JTBD statement plus a
short user-flow narrative or step list (3–10 steps) describing how the
user accomplishes the job using this feature. JTBD format suggestion:
"When <situation>, I want to <motivation>, so I can <expected outcome>."
-->

### Primary Jobs-to-be-Done

- When I am a buyer who has confirmed a booking, I want to pay via my preferred method (UPI, card, net-banking, Paytm Wallet, or BNPL) so I can complete the booking in one step without leaving the app.
- When I am a seller whose session has been completed, I want funds to be automatically released to my linked bank account within the defined payout schedule, so I can trust that I will be paid without manual follow-up.
- When a booking is cancelled, I want the applicable refund (full or partial per policy) to be automatically initiated to my original payment method, so disputes are prevented.
- When I am a seller, I want a GST-compliant invoice generated and downloadable for every completed transaction, so I can meet my tax obligations.

### User Flow

Payment Flow (PRD §5.4):
1. Buyer confirms booking (Instant Booking or Request-to-Book accepted) → redirected to payment step.
2. Buyer selects payment method: UPI (PhonePe, GPay, Paytm UPI), Debit/Credit Card, Net-Banking, Paytm Wallet, Amazon Pay, BNPL (Simpl, LazyPay).
3. Payment processed via Razorpay; on success, funds held in escrow with status=escrowed.
4. Booking status updated to confirmed; buyer and seller notified.

Escrow Release (PRD §5.4):
1. Session date+time passes and booking is marked completed by either party (or auto-completed 1 hour after session end time).
2. Platform deducts commission (% defined in Revenue settings).
3. Net amount disbursed to seller's linked bank account; payout initiated within T+2 business days.

Refund Flow:
1. Cancellation event (buyer or seller) triggers refund logic.
2. If cancellation ≥ 24 hours before session: full refund of escrow amount to buyer's original payment method initiated within 24 hours.
3. If cancellation < 24 hours: partial refund per policy; remainder disbursed to seller as compensation.
4. Razorpay refund API called; refund reflects in buyer's account within 5–7 business days.

GST Invoicing:
1. On payout release, system generates a GST-compliant invoice (seller as service provider, platform as marketplace facilitator).
2. Invoice downloadable by both parties from booking history.

## Specific User Persona

<!--
REQUIRED. "Populated" means: either (a) an explicit reference to the
Vision's target persona unchanged, or (b) a narrowed persona that
inherits from the Vision target user and names the additional
qualifications. Either way, the five-element grounding (name, role,
situation, pain, motivation) must remain satisfied.
-->

Buyer side: Inherits the Vision target user — Rohan, Busy Professional, Hyderabad (age 31, Telangana). Pain: wants to pay securely via UPI without entering card details repeatedly; motivation: one-tap UPI payment that feels as safe as Swiggy/Zomato checkout.

Seller side:
- Priya (34, Nashik, Maharashtra) — home chef; pain: cash-only payments from word-of-mouth clients create income unpredictability; motivation: guaranteed payment via escrow released promptly after each session.
- Arjun (27, Bengaluru, Karnataka) — fitness trainer; pain: chasing clients for payment after sessions; motivation: auto-payout to bank account within T+2 days.
- Fatima (29, Lucknow, Uttar Pradesh) — beauty professional; low-moderate tech comfort; motivation: simple, trustworthy payment tracking without needing accounting software.

## Success Metrics

<!--
REQUIRED. Metric-Capture detector applies. "Populated" means: 1–3
feature-level metrics, each with name + baseline + target + time window,
AND an explicit ladder-up statement describing how each feature metric
contributes to a Vision metric. A feature metric with no ladder-up
linkage to a Vision metric is not populated.
-->

1. Payment Success Rate (payments attempted / payments completed) — baseline unknown — to be measured at launch (first 30 days post-launch establishes the baseline), target >98%, window 12 months post-launch. Ladder-up: failed payments directly reduce Completed Booking Sessions (Vision North-Star); every percentage point of payment failure reduces the conversion pipeline.
2. Refund Processing Time — baseline unknown — to be measured at launch, target <24 hours for full refunds, window 12 months post-launch. Ladder-up: fast refunds increase buyer trust and App Store Rating (Vision supporting metric >4.3/5).
3. Seller Payout Cycle Time — baseline unknown — to be measured at launch, target ≤T+2 business days, window 12 months post-launch. Ladder-up: reliable fast payouts increase Active Sellers (Vision supporting metric target 10,000, 6 months post-launch) by ensuring sellers trust the platform enough to stay active.

## Scope Boundaries

<!--
REQUIRED. "Populated" means: two bulleted lists — what the feature DOES
and what it explicitly DOES NOT do. The "does not" list cannot be empty;
naming non-goals at the feature level is the mechanism that prevents
silent scope creep into the Build phase.
-->

### In Scope

From PRD §5.4 Payments & Escrow:
- Payment Gateway Integration — Razorpay as primary aggregator for UPI (PhonePe, GPay, Paytm UPI), Debit/Credit Card, Net-Banking, Paytm Wallet, Amazon Pay, BNPL (Simpl, LazyPay). [P0]
- Escrow Hold — funds held in escrow from booking confirmation until session completion. [P0]
- Automatic Payout Release — net amount (after platform commission) disbursed to seller's linked bank account within T+2 business days after session completion. [P0]
- Cancellation Refund — full or partial refund to buyer's original payment method based on notice period policy. [P0]
- GST-Compliant Invoicing — system-generated invoice for every completed transaction; downloadable by buyer and seller. [P0]
- Platform Commission Deduction — configurable commission rate deducted from escrow before seller payout. [P0]
- Payment History Dashboard — buyer and seller see all transactions, refunds, and payouts. [P0]
- Fraud Detection — Razorpay's built-in fraud detection and risk scoring for card and UPI transactions. [P0]
- Seller Bank Account Linking — seller links verified bank account (IFSC + account number) for payouts via Razorpay. [P0]

### Out of Scope

- International payments / foreign currency — Vision Non-Goal #1 restricts v1.0 to India-only transactions in INR only.
- Proprietary in-house payment processing — v1 uses Razorpay as payment aggregator; no in-house payment infrastructure.
- Physical-product purchase flows (e.g., buying ingredients bundled with a session) — Vision Non-Goal #3.
- Subscription / recurring auto-charge for recurring bookings — each recurring booking occurrence billed individually; no auto-debit mandate in v1.
- Seller wallet / in-app balance for payouts — payouts go directly to seller's linked bank account; no in-app wallet for sellers.
- Dispute resolution arbitration payments — dispute resolution is handled by Trust & Safety (Feature 6); Payments only processes policy-driven refunds.
- B2B invoicing / corporate billing — Vision Non-Goal #6 defers B2B bookings to Phase 3.

## Constraints and Dependencies

<!--
REQUIRED. "Populated" means: feature-specific constraints (technical,
data, performance, UX, regulatory) AND feature-specific dependencies
(external services, internal modules, other features). "None" is
acceptable only with a one-line rationale per empty category.
-->

### Constraints

Regulatory & Compliance (PRD §6.2):
- PCI-DSS compliance: no raw card data stored on SkillConnect servers; all card data handled exclusively by Razorpay's PCI-DSS certified vault.
- GST Act compliance: invoices must include GSTIN, HSN/SAC code, tax breakdown, and sequential invoice number.
- DPDP Act 2023: payment data retention limited to statutory minimum; explicit consent for storing payment method details.
- RBI guidelines for escrow accounts: escrow account structure and payout timing must comply with RBI norms for marketplace payment aggregators.

Performance (PRD §6.1):
- Payment initiation to confirmation must complete in < 5 seconds (Razorpay SLA).
- Payout processing must be initiated within 24 hours of session completion.

Security (PRD §6.2):
- All payment API calls encrypted in transit (TLS 1.3).
- OWASP Top 10 mitigations, particularly for payment endpoints.
- Razorpay webhook signature verification mandatory for all payment events.

Fraud & Risk:
- Razorpay's fraud scoring must be enabled for all card and UPI transactions.
- Transactions flagged as high-risk by Razorpay must be held for manual review before escrow confirmation.

### Dependencies

- Razorpay — primary payment aggregator for all payment methods (UPI, card, net-banking, wallets, BNPL); escrow account management; refund API; fraud detection.
- Paytm Wallet / Amazon Pay — wallet payment methods surfaced via Razorpay's wallet integration.
- Simpl / LazyPay — BNPL providers integrated via Razorpay.
- Booking & Scheduling feature (Feature 3) — payment is triggered by booking confirmation event; cancellation event triggers refund.
- GST registration and GSTIN — required for legal invoice generation; SkillConnect must be registered as a GST marketplace facilitator.
- Seller bank account verification service — IFSC + account number verification before first payout (e.g., via Razorpay's bank account verification API).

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
- **title**: Buyer pays via UPI through Razorpay; funds captured into escrow on success
- **preconditions**: Confirmed booking exists (bookingId=booking-101) for seller Priya (sellerId=seller-001) and buyer Rohan (buyerId=buyer-001); session scheduled 2026-07-10T11:00:00+05:30; price_inr=1000; Razorpay sandbox reachable; buyer has a valid UPI VPA "rohan@upi"; no prior payment exists for this booking.
- **mock_inputs**: POST /api/v1/payments with body `{"booking_id": "booking-101", "method": "upi", "vpa": "rohan@upi", "amount_inr": 1000}`; Razorpay sandbox returns payment_id="pay_TESTSUCCESS001" with status="captured"; Razorpay webhook payment.captured posted to /api/v1/payments/webhook with valid HMAC signature.
- **expected_outputs**: Payment record created with status="escrowed", razorpay_payment_id="pay_TESTSUCCESS001", amount_inr=1000; booking-101 status transitions to "confirmed"; push + SMS notification "Payment received" sent to buyer and "Booking confirmed" sent to seller within 30 seconds; no raw card or UPI credential persisted on SkillConnect servers.
- **assertion**: POST /api/v1/payments returns HTTP 201 with `{"status": "escrowed", "booking_id": "booking-101", "amount_inr": 1000, "razorpay_payment_id": "pay_TESTSUCCESS001"}`; GET /api/v1/payments?booking_id=booking-101 returns exactly one record with status="escrowed"; GET /api/v1/bookings/booking-101 returns `{"status": "confirmed"}`; database column payments.card_number is null/absent.

### Scenario TS-002

- **id**: TS-002
- **title**: Escrow auto-released to seller after session completion with 12% commission deducted
- **preconditions**: Booking (bookingId=booking-102) has status="confirmed" with escrowed payment of INR 2000 (razorpay_payment_id="pay_TESTPAYOUT002"); seller Arjun (sellerId=seller-002) has a verified linked bank account (ifsc="HDFC0000123", account_number_last4="6789", verification_status="verified"); session end time was 2026-07-12T09:00:00+05:30; current system time is 2026-07-12T10:00:00+05:30 (one hour after session end → auto-completed); platform commission rate is configured at 12%; Razorpay payout sandbox reachable.
- **mock_inputs**: System job `escrow_release_worker` runs at 2026-07-12T10:00:00+05:30 and processes booking-102; Razorpay Payouts API returns payout_id="pout_TESTPAYOUT002" with status="processed".
- **expected_outputs**: Booking status transitions to "completed"; payment status transitions from "escrowed" to "released"; payout record created with gross_amount_inr=2000, commission_inr=240 (12% of 2000), net_amount_inr=1760, razorpay_payout_id="pout_TESTPAYOUT002", expected_credit_by=2026-07-14 (T+2 business days); seller receives push + SMS "Payout of INR 1760 initiated" within 60 seconds.
- **assertion**: GET /api/v1/bookings/booking-102 returns `{"status": "completed"}`; GET /api/v1/payouts?booking_id=booking-102 returns exactly one record with `{"gross_amount_inr": 2000, "commission_inr": 240, "net_amount_inr": 1760, "status": "processed", "razorpay_payout_id": "pout_TESTPAYOUT002"}`; GET /api/v1/payments?booking_id=booking-102 returns status="released".

### Scenario TS-003

- **id**: TS-003
- **title**: Buyer cancels ≥ 24 hours before session — full escrow refund initiated to original payment method
- **preconditions**: Confirmed booking (bookingId=booking-103) for buyer Rohan (buyerId=buyer-001) and seller Priya (sellerId=seller-001); session scheduled 2026-07-15T14:00:00+05:30; escrow holds INR 1500 (razorpay_payment_id="pay_TESTREFUND003", method="card"); current system time is 2026-07-13T10:00:00+05:30 (52 hours before session, ≥ 24h threshold); Razorpay refund sandbox reachable.
- **mock_inputs**: DELETE /api/v1/bookings/booking-103 with body `{"cancelled_by": "buyer-001", "reason": "change of plans"}`; Razorpay Refunds API returns refund_id="rfnd_TESTREFUND003" with status="processed".
- **expected_outputs**: Booking status transitions to "cancelled"; payment status transitions to "refunded"; refund record created with amount_inr=1500 (100% of escrow), razorpay_refund_id="rfnd_TESTREFUND003", target="original_payment_method", expected_credit_by within 7 business days; seller receives push + SMS "Booking cancelled"; seller calendar slot 2026-07-15T14:00 becomes available; no payout record is created for this booking.
- **assertion**: DELETE returns HTTP 200 with `{"status": "cancelled", "refund_amount_inr": 1500, "refund_status": "processed", "razorpay_refund_id": "rfnd_TESTREFUND003"}`; GET /api/v1/payments?booking_id=booking-103 returns status="refunded"; GET /api/v1/payouts?booking_id=booking-103 returns an empty list; GET /api/v1/bookings/booking-103 returns `{"status": "cancelled"}`.

### Scenario TS-004

- **id**: TS-004
- **title**: GST-compliant invoice generated and downloadable on payout release
- **preconditions**: Booking (bookingId=booking-104) has transitioned to status="completed" with a successful payout (payout_id="pout_TESTGST004", gross_amount_inr=1000, commission_inr=120, net_amount_inr=880); seller Fatima (sellerId=seller-003) has a registered GSTIN="09ABCDE1234F1Z5" on file; platform GSTIN="36AAAAA0000A1Z5" is configured; buyer Rohan (buyerId=buyer-001) is logged in; HSN/SAC code "999293" (other education and training services) is configured for the seller's category; invoice sequence counter is at INV-2026-000041 prior to this run.
- **mock_inputs**: System event `payout.released` for booking-104 triggers the invoice-generation worker at 2026-07-12T10:01:00+05:30; buyer makes a subsequent call GET /api/v1/invoices/{invoice_id}.pdf.
- **expected_outputs**: Exactly two invoice records are created and persisted: (1) seller-to-buyer service invoice with invoice_number="INV-2026-000042", seller_gstin="09ABCDE1234F1Z5", buyer_name="Rohan", hsn_sac="999293", taxable_value_inr=847.46, cgst_inr=76.27, sgst_inr=76.27, total_inr=1000.00 (18% GST split CGST/SGST intra-state), invoice_date=2026-07-12; (2) platform-to-seller commission invoice with invoice_number="INV-2026-000043", platform_gstin="36AAAAA0000A1Z5", commission_taxable_inr=101.69, igst_inr=18.31, total_inr=120.00; both invoices are downloadable as PDF from buyer and seller booking history.
- **assertion**: GET /api/v1/invoices?booking_id=booking-104 returns exactly two records with invoice_numbers `["INV-2026-000042", "INV-2026-000043"]` in sequential order; GET /api/v1/invoices/INV-2026-000042 returns body containing fields `gstin`, `hsn_sac`, `cgst_inr`, `sgst_inr`, `invoice_number`, `invoice_date`, and `total_inr=1000.00`; GET /api/v1/invoices/INV-2026-000042.pdf returns HTTP 200 with Content-Type="application/pdf"; PDF byte-length > 0.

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

