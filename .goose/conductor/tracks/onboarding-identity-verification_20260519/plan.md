# Plan — Onboarding & Identity Verification

- **track_id**: onboarding-identity-verification_20260519
- **spec**: ./spec.md
- **status markers**: `[ ]` not started · `[~]` in progress · `[x]` done ·
  `[-]` cancelled · `[!]` blocked

## Phase 1 - Account, OTP login, and role selection

- [x] **T1.1**: Add `users` and `user_role` schema + migration (19b2d3e)
  - Route: tdd-code
  - Job: Define the `users` table (uuid id, mobile_e164 unique nullable,
    email nullable, role enum {seller, buyer}, auth_method enum,
    created_at, updated_at) and write the forward + reverse migration.
  - Done: Migration applies cleanly on a fresh test DB and the reverse
    migration drops the table.
  - Evidence: `pytest tests/onboarding/test_users_schema.py` green AND
    `flyway migrate && flyway undo` round-trips with no diff.
- [x] **T1.2**: SMS OTP issue + verify endpoints (046312e)
  - Route: tdd-code
  - Job: Implement `POST /api/v1/auth/otp/request` and
    `POST /api/v1/auth/otp/verify` against a pluggable SMS-gateway client
    (real adapter + in-memory test fake). On verify-success, mint a
    session token and create-or-fetch the `users` row.
  - Done: Endpoints return the spec'd responses; rate-limit on
    `/request` (5 / 10 min / number) is enforced.
  - Evidence: `pytest tests/onboarding/test_otp_flow.py -k "issue or
    verify or ratelimit"` green; AC-001 / AC-002 OTP steps covered.
- [x] **T1.3**: Role selection + toggle endpoint (ca75f01)
  - Route: tdd-code
  - Job: Wire role capture into the OTP-verify response payload
    (`role` accepted on the verify request) and implement
    `PATCH /api/v1/users/{userId}/role` to flip.
  - Done: Stored role round-trips through GET; PATCH updates and the
    response surfaces the alternate profile schema.
  - Evidence: `pytest tests/onboarding/test_role_selection.py` green —
    satisfies AC-004.

## Phase 2 - Seller and buyer profiles

- [ ] **T2.1**: Seller profile schema + create / read endpoints
  - Route: tdd-code
  - Job: `seller_profiles` table (user_id FK, name, photo_asset_id, bio,
    city, skill_categories[], years_experience, languages[]) plus
    `POST /api/v1/seller/{userId}/profile` and `GET …/profile`.
  - Done: Required-field validation returns HTTP 422 with a structured
    `field_errors[]` payload; happy path stores + returns the profile.
  - Evidence: `pytest tests/onboarding/test_seller_profile.py` green;
    parametrized missing-field cases assert AC-005.
- [ ] **T2.2**: Buyer profile schema + create / read endpoints
  - Route: tdd-code
  - Job: `buyer_profiles` (user_id FK, name, photo_asset_id nullable,
    location, saved_addresses[], payment_method_refs[]) plus
    `POST /api/v1/buyer/{userId}/profile`, `GET …/profile`,
    `POST …/addresses`, `POST …/payment-methods` (opaque ref only).
  - Done: Default-empty lists; append endpoints reflect on subsequent
    GET; min-field acceptance per AC-006.
  - Evidence: `pytest tests/onboarding/test_buyer_profile.py` green.
- [ ] **T2.3**: Photo-asset upload helper
  - Route: tdd-code
  - Job: Pre-signed-URL upload helper (`POST /api/v1/assets/photo`)
    returning `{ asset_id, upload_url }`; backed by S3-compatible
    storage with a test-rig MinIO fixture.
  - Done: Upload + retrieve round-trip works in tests; asset_id resolves
    to a fetchable URL through the profile read.
  - Evidence: `pytest tests/onboarding/test_photo_assets.py` green.

## Phase 3 - KYC, blue-tick badge, and background check

- [ ] **T3.1**: DigiLocker KYC client + sandbox adapter
  - Route: tdd-code
  - Job: Implement a `DigiLockerClient` interface with a real adapter
    and a deterministic sandbox adapter that recognizes Aadhaar
    `1234-5678-9012` as `verified` and other values as `pending`/`failed`.
  - Done: Client is stateless, retries idempotently, surfaces
    `KycResult{status, reference_id, verified_at}`.
  - Evidence: `pytest tests/onboarding/test_digilocker_client.py` green.
- [ ] **T3.2**: Aadhaar KYC submit endpoint + non-persistence guard
  - Route: tdd-code
  - Job: `POST /api/v1/seller/{userId}/kyc/aadhaar` accepts the Aadhaar
    number, calls the DigiLocker client, stores **only**
    `kyc_status`, `kyc_reference_id`, and `verified_at`; raw Aadhaar
    is never persisted, logged, or cached.
  - Done: Endpoint flips `kyc_status` to `verified` on sandbox happy
    path; storage + log grep confirms no raw Aadhaar digits remain.
  - Evidence: `pytest tests/onboarding/test_aadhaar_kyc.py` green AND
    `tests/onboarding/test_no_raw_aadhaar.py` (greps fixtures + log
    capture for `\b\d{4}-\d{4}-\d{4}\b`) green — partial AC-010.
- [ ] **T3.3**: Blue-tick Identity Verification badge gating
  - Route: tdd-code
  - Job: Compute `badge: "identity_verified"` on seller profile read
    from `kyc_status == "verified"`; expose it in the GET response and
    via a `badges[]` field for forward-compat.
  - Done: GET returns `identity_verified` iff KYC is verified;
    pending/failed states omit the badge.
  - Evidence: `pytest tests/onboarding/test_blue_tick_badge.py` green —
    closes AC-007 and the badge half of AC-001.
- [ ] **T3.4**: DPDP consent audit log
  - Route: tdd-code
  - Job: Append-only `consent_audit` table written on every KYC submit
    and profile-create; rows hold `(user_id, purpose, consent_version,
    created_at)` only. Provide a `GET /api/v1/users/{userId}/consents`
    read endpoint.
  - Done: Submit flows write a row; rows are immutable (update/delete
    rejected at the DB or repo layer); reads return chronological list.
  - Evidence: `pytest tests/onboarding/test_consent_audit.py` green —
    closes the consent-log half of AC-010.
- [ ] **T3.5**: Background-check badge endpoint + webhook (P1)
  - Route: tdd-code
  - Job: `POST /api/v1/seller/{userId}/background-check` initiates a
    vendor request and stores a `pending` state; vendor-callback
    webhook `POST /api/v1/webhooks/background-check` flips
    `background_checked` to `true` on success. KYC flow is unaffected.
  - Done: Happy path + failure path tested with a vendor fake;
    seller GET surfaces `background_checked` boolean.
  - Evidence: `pytest tests/onboarding/test_background_check.py` green
    — closes AC-008.

## Phase 4 - Google and Apple SSO

- [ ] **T4.1**: Google SSO endpoint
  - Route: tdd-code
  - Job: `POST /api/v1/auth/google` accepts a Google ID token, verifies
    it against a Google-issuer JWKS (test rig stubs the JWKS), creates
    or fetches the user with `auth_method = google_sso`, persists the
    selected role, returns HTTP 201 with `{ user_id, role, auth_method }`.
  - Done: Sandbox token for `test-user@gmail.com` produces the AC-003
    response shape; invalid tokens return HTTP 401.
  - Evidence: `pytest tests/onboarding/test_google_sso.py` green —
    closes AC-003.
- [ ] **T4.2**: Apple SSO endpoint
  - Route: tdd-code
  - Job: `POST /api/v1/auth/apple` mirroring T4.1 against Apple's
    identity-token issuer with `auth_method = apple_sso`.
  - Done: Parity with Google path; Apple-issuer JWKS stub honoured.
  - Evidence: `pytest tests/onboarding/test_apple_sso.py` green —
    closes AC-009.

## Phase 5 - Compliance, security, and accessibility gates

- [ ] **T5.1**: TLS 1.3 enforcement integration test
  - Route: tdd-code
  - Job: Spin the onboarding service behind the test reverse proxy and
    assert that TLS 1.0/1.1/1.2 handshakes are rejected; 1.3 succeeds.
  - Done: Integration test red on a misconfigured proxy fixture, green
    on the correct one.
  - Evidence: `pytest tests/onboarding/test_tls_enforcement.py` green —
    partial AC-011.
- [ ] **T5.2**: At-rest AES-256 verification
  - Route: tdd-code
  - Job: Add a repository-level test that asserts the DB volume + S3
    bucket fixtures are AES-256-encrypted (KMS key fingerprint + LUKS
    cipher inspection in the rig) before profile / KYC writes occur.
  - Done: Test fails on an unencrypted fixture and passes on the
    encrypted one.
  - Evidence: `pytest tests/onboarding/test_at_rest_encryption.py`
    green — partial AC-011.
- [ ] **T5.3**: OWASP Top-10 scan job
  - Route: manual
  - Job: Add a CI job that runs a static + dependency scanner (e.g.
    Semgrep OWASP ruleset + Trivy) against the onboarding service and
    fails the build on any High-severity finding.
  - Done: CI job present in the pipeline definition, gating the
    onboarding-service build; pipeline run succeeds on a clean tree
    and fails on a planted high-severity finding.
  - Evidence: Linked CI run URL on a green main commit AND a linked
    failing run with the planted issue — closes the OWASP half of
    AC-011.
- [ ] **T5.4**: WCAG 2.1 AA automated audit
  - Route: tdd-code
  - Job: axe-core audit harness over the React web onboarding screens
    (OTP entry, role pick, seller profile, buyer profile, KYC submit,
    badge view).
  - Done: Suite reports zero AA violations on the reference build.
  - Evidence: `npm run test:a11y -- onboarding` green — closes
    AC-012's a11y half.
- [ ] **T5.5**: 16px minimum web font styleguide rule
  - Route: context-styleguide
  - Job: Add a styleguide rule to the project styleguides set asserting
    minimum 16px body / form text on web and a high-contrast token
    palette; document where the rule is enforced (ESLint / stylelint +
    design tokens for React).
  - Done: Rule is present in `.goose/conductor/code_styleguides/` and
    referenced from the onboarding React module README.
  - Evidence: `goose context styleguide --validate onboarding` passes
    (or equivalent harness check) — closes the typography half of
    AC-012.
- [ ] **T5.6**: Right-to-erasure endpoint
  - Route: tdd-code
  - Job: `DELETE /api/v1/users/{userId}` performs DPDP-compliant
    erasure: profile rows + consent rows are tombstoned, photo assets
    deleted, KYC reference rows hard-deleted; audit row recording the
    erasure is the only retained trace.
  - Done: After deletion, profile GET returns 404 and a re-OTP with the
    same number creates a fresh account.
  - Evidence: `pytest tests/onboarding/test_right_to_erasure.py` green
    — extends AC-010.

## Phase 6 - System acceptance

- [ ] **T6.1**: End-to-end run of TS-001 (seller OTP + Aadhaar KYC)
  - Route: tdd-code
  - Job: System-level test driving the public HTTP surface end-to-end
    against the sandbox SMS gateway and DigiLocker adapter for the
    seller flow, asserting the exact AC-001 response payload.
  - Done: Single test exercises OTP request/verify → profile create →
    Aadhaar KYC → seller GET; passes deterministically.
  - Evidence: `pytest tests/system/test_ts_001_seller_onboarding.py`
    green — closes AC-001.
- [ ] **T6.2**: End-to-end run of TS-002 (buyer OTP)
  - Route: tdd-code
  - Job: System-level test for the buyer OTP onboarding asserting the
    AC-002 response shape (`role: buyer`, empty default lists).
  - Done: Test green; default-empty `saved_addresses` and
    `payment_methods` asserted.
  - Evidence: `pytest tests/system/test_ts_002_buyer_onboarding.py`
    green — closes AC-002.
- [ ] **T6.3**: End-to-end run of TS-003 (Google SSO)
  - Route: tdd-code
  - Job: System-level test calling `POST /api/v1/auth/google` with the
    sandbox token, asserting the AC-003 201-response shape and that no
    OTP record is created.
  - Done: Test green; asserts side effect that `otp_requests` is
    untouched on this path.
  - Evidence: `pytest tests/system/test_ts_003_google_sso.py` green —
    closes AC-003.
- [ ] **T6.4**: Documentation update for onboarding API
  - Route: docs-inline
  - Job: Inline-document the public endpoints (`/auth/otp/*`,
    `/auth/google`, `/auth/apple`, `/seller/{id}/*`, `/buyer/{id}/*`,
    `/users/{id}`) with request / response examples drawn from the
    AC tests; regenerate the OpenAPI artifact.
  - Done: Doc strings render in the OpenAPI artifact; each endpoint
    has at least one example pulled from a TS test.
  - Evidence: `make openapi` regenerates without diff churn on a clean
    tree; spot-check by reading the generated artifact.
- [ ] **T6.5**: Track context validation sweep
  - Route: context-validate
  - Job: Run the conductor context validator across this track's
    spec, plan, and metadata to catch dangling references before the
    track is closed.
  - Done: Validator reports zero errors and zero warnings against
    this track.
  - Evidence: `goose context validate
    --track onboarding-identity-verification_20260519` exits 0.

## Checkpoints

| Phase | Status | SHA |
|---|---|---|
| Phase 1 | verified | 92e5d8f |
| Phase 2 | pending | |
| Phase 3 | pending | |
| Phase 4 | pending | |
| Phase 5 | pending | |
| Phase 6 | pending | |
