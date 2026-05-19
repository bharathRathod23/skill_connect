# Track: Onboarding & Identity Verification

- **id**: onboarding-identity-verification_20260519
- **type**: feature
- **status**: active
- **priority**: P0
- **feature_id**: onboarding-identity-verification
- **source PRD**: `.goose/conductor/prd/features/onboarding-identity-verification.md`
- **created**: 2026-05-19T04:47:01Z

## Files

- [spec.md](./spec.md) — frozen acceptance criteria (AC-001…AC-012).
- [plan.md](./plan.md) — 6 phases, 24 tasks, each with route + done + evidence.
- [metadata.json](./metadata.json) — registry-shaped metadata.

## Summary

Day-one registration surface for both sides of the SkillConnect marketplace:
passwordless mobile-OTP sign-up, role selection (seller / buyer), seller and
buyer profile creation, Aadhaar KYC via DigiLocker, optional third-party
background-check badge, and an Identity Verification blue-tick badge issued
on cleared seller profiles. Includes the compliance (UIDAI, DPDP, OWASP,
TLS 1.3, AES-256) and accessibility (WCAG 2.1 AA, 16sp minimum) gates that
must be green before the track can close.

## Phases at a Glance

1. **Account, OTP login, and role selection** — users table, OTP issue/verify,
   role capture + toggle.
2. **Seller and buyer profiles** — schemas, create / read endpoints, photo
   asset upload helper.
3. **KYC, blue-tick badge, and background check** — DigiLocker client,
   Aadhaar submit + non-persistence guard, badge gating, consent audit log,
   optional vendor background check.
4. **Google and Apple SSO** — `/api/v1/auth/google`, `/api/v1/auth/apple`.
5. **Compliance, security, and accessibility gates** — TLS 1.3 + AES-256
   enforcement tests, OWASP scan job, axe-core audit, 16sp styleguide rule,
   DPDP right-to-erasure endpoint.
6. **System acceptance** — end-to-end TS-001 / TS-002 / TS-003 runs,
   OpenAPI doc refresh, context validation sweep.
