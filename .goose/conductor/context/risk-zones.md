# Risk Zones

> Source: Context Wizard. Risk zones flag areas where caution is warranted —
> high-churn modules, frequently-reverted files, brittle integration points,
> and known hazards. `history-derived` is the typical provenance.

## Hot Spots

_(needs-more-evidence)_

## Revert-Prone Areas

_(needs-more-evidence)_

## Brittle Integrations

Anticipated brittle integration points (from PRD; none implemented yet):

- **Payments + escrow** — Razorpay (UPI/cards/net-banking), escrow hold with auto-release 24h post-session, automated refund pipeline (5–7 business days), and GST invoice generation. Failure modes touch real money.
- **Aadhaar KYC via DigiLocker** — UIDAI compliance, the no-storage-post-KYC rule, and blue-tick badge issuance.
- **In-app chat with PII masking** — phone numbers and personal contact details must never leak in plain text (PRD §5.5).
- **SOS / safety flow** — emergency button broadcasting location to a registered contact and platform ops; high-stakes correctness.

## Must-Not-Touch Zones

No production surface exists yet, but the PRD non-functional and trust-and-safety sections name the contract surfaces that will need extra care once implemented: Aadhaar / KYC handling (UIDAI rules, no Aadhaar storage post-KYC), payment handling (PCI-DSS via Razorpay; no raw card data stored), DPDP Act 2023 data flow (explicit consent, right to erasure, data minimisation), seller payout pipeline, and review moderation queue. The repo's `AGENTS.md` carries a literal `<DO_NOT_TOUCH>` placeholder that has not yet been filled in.

## Provenance

See `context-manifest.yaml`.
