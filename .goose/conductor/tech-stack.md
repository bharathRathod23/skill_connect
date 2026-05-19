# Technology Stack

## Frontend

### Framework

**Choice:** React (web)
**Version:** React 18.x

**Rationale:**
Web-first for the current scope. The onboarding surface targets web browsers;
Android (Jetpack Compose) is planned for a future track but is out of scope here.

### State Management

**Choice:** TBD (React Context + hooks for local state; global state library to be chosen when needed)
**Version:** N/A

**Rationale:**
Onboarding flows are linear and mostly server-driven; a heavy state library is
not needed until cross-feature shared state emerges.

### Styling

**Choice:** TBD (CSS Modules or Tailwind CSS)
**Version:** TBD

**Rationale:**
To be finalised when the first UI component is built. Either integrates well
with React 18 + Vite/Next.js.

### Additional Frontend Libraries

| Library      | Purpose                        | Version         |
| ------------ | ------------------------------ | --------------- |
| axe-core     | Automated WCAG 2.1 AA auditing | ^4.x            |
| Lighthouse CI | Web performance gate (score ≥ 90) | latest        |
| ESLint + stylelint | Linting + font/contrast rules | latest       |

## Backend

### Language

**Choice:** Python
**Version:** 3.11+

**Rationale:**
pytest fixtures map cleanly to the planned vendor/test-rig fakes (DigiLocker
sandbox, MinIO, JWKS stubs) and keep all AC evidence under one runner.

### Framework

**Choice:** TBD (FastAPI or Django REST Framework)
**Version:** TBD

**Rationale:**
To be confirmed at T1.1. FastAPI is the default preference for its async
support and automatic OpenAPI generation; DRF is the fallback if ORM
integration weight is preferred.

### Database

#### Primary Database

**Choice:** PostgreSQL
**Version:** 15+

**Rationale:**
Onboarding data is highly relational (users ↔ profiles ↔ KYC ↔ consent) and
the DPDP audit log benefits from DB-enforced immutability. PostgreSQL provides
the enum types, UUID columns, and row-level append-only constraints needed.

#### Migration Tooling

**Choice:** Flyway
**Version:** 10.x (community edition)

**Rationale:**
Versioned SQL migrations (`V<n>__description.sql`) keep the migration history
explicit and auditable. Flyway CLI (`flyway migrate` / `flyway undo`) is
invoked in tests and CI; no ORM migration layer is introduced.

#### Secondary Database

**Choice:** N/A for v1
**Purpose:** No secondary store required at this stage.

### Additional Backend Libraries

| Library              | Purpose                                      | Version  |
| -------------------- | -------------------------------------------- | -------- |
| pytest               | Test runner for all AC evidence              | ^7.x     |
| pytest-asyncio       | Async test support                           | latest   |
| boto3 / s3transfer   | S3-compatible object storage client          | latest   |
| httpx / requests     | HTTP client for vendor adapters              | latest   |
| python-jose / PyJWT  | Server-side JWKS token verification          | latest   |

## Infrastructure

### Hosting

**Provider:** TBD
**Environment:** TBD

**Services Used:**

- S3-compatible object storage (AWS S3 in prod; MinIO for local dev + tests)
- SMS gateway (OTP delivery; provider TBD — e.g. Twilio, MSG91)
- DigiLocker / UIDAI API (Aadhaar KYC)

### CI/CD

**Platform:** TBD (GitHub Actions assumed)

**Pipeline Stages:**

1. Lint + type-check (Python + frontend)
2. Unit + integration tests (`pytest` suite)
3. OWASP scan (Semgrep OWASP ruleset + Trivy)
4. Flyway migrate on ephemeral test DB + test run + Flyway undo

### Monitoring

**APM:** TBD
**Logging:** TBD
**Alerting:** TBD

### Additional Infrastructure

| Service     | Purpose                           | Provider            |
| ----------- | --------------------------------- | ------------------- |
| MinIO       | S3-compatible test fixture        | Local / Docker      |
| JWKS stub   | Google/Apple token verification test rig | In-process fake |

## Security & Compliance Gates

| Gate             | Tool                   | When            |
| ---------------- | ---------------------- | --------------- |
| OWASP Top-10     | Semgrep OWASP ruleset + Trivy | CI (every build) |
| WCAG 2.1 AA      | axe-core               | CI (frontend build) |
| Web performance  | Lighthouse CI (score ≥ 90) | CI (frontend build) |
| TLS 1.3 enforcement | Integration test rig | pytest suite   |
| AES-256 at-rest  | KMS/LUKS fixture check | pytest suite    |

## Development Tools

### Package Manager

**Choice:** pip + venv (backend); npm (frontend)
**Version:** pip 23+; npm 10+

### Testing

| Type        | Tool                         | Coverage Target        |
| ----------- | ---------------------------- | ---------------------- |
| Unit        | pytest                       | All AC evidence tasks  |
| Integration | pytest (with DB + MinIO rig) | All endpoint ACs       |
| E2E         | pytest (system tests)        | TS-001, TS-002, TS-003 |
| a11y        | axe-core (`npm run test:a11y`) | Zero WCAG 2.1 AA violations |

### Linting & Formatting

**Linter:** ESLint (frontend), Ruff or Flake8 (backend)
**Formatter:** Prettier (frontend), Black (backend)
**Config:** TBD per-module

### Additional Dev Tools

| Tool        | Purpose                                        |
| ----------- | ---------------------------------------------- |
| Flyway CLI  | Database migration management                  |
| MinIO       | Local S3-compatible object storage fixture     |
| Semgrep     | OWASP static analysis in CI                    |
| Trivy       | Dependency + container vulnerability scanning  |

## Decision Log

### Decision 1 — Backend language and test framework

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
The plan requires vendor/test-rig fakes (DigiLocker sandbox, MinIO fixture,
JWKS stubs) that need a flexible fixture system.

**Decision:**
Python + pytest. Pytest fixtures map cleanly to the planned fakes and keep all
AC evidence under one runner.

**Alternatives considered:** Node.js + Jest/Vitest, Go + go test, Kotlin/Spring + JUnit

**Consequences:**

- All `Evidence:` lines in plan.md use `pytest …` commands.
- S3 client: boto3; JWKS: python-jose or PyJWT.

---

### Decision 2 — Primary database and migration tooling

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
Onboarding data is highly relational; DPDP audit log needs immutability.

**Decision:**
PostgreSQL (15+) as the RDBMS. Flyway (versioned SQL migrations) as the
migration tool. All migration evidence uses `flyway migrate && flyway undo`.

**Alternatives considered:** MySQL/MariaDB, MongoDB, SQLite for dev only; Alembic, Liquibase

**Consequences:**

- T1.1 migration is a Flyway versioned file (`V1__init_users.sql`).
- CI spins a PostgreSQL container for integration tests.
- `make migrate-up/down` references replaced with `flyway migrate/undo`.

---

### Decision 3 — Object storage for profile photos

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
Profile photos need scalable binary storage; the API server should not proxy
binary uploads.

**Decision:**
S3-compatible object storage with presigned-URL uploads. MinIO used as the
local dev + test fixture.

**Alternatives considered:** GCS, Azure Blob, backend-proxied uploads, DB BLOBs

**Consequences:**

- T2.3 builds a presigned-URL helper backed by boto3.
- Tests use a MinIO Docker fixture.

---

### Decision 4 — SSO token verification model

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
Google and Apple SSO tokens need verification without trusting the client.

**Decision:**
Server-side ID-token verification against issuer JWKS endpoints (stubbed in
tests). The backend is the sole identity arbiter.

**Alternatives considered:** Managed IdP (Auth0/Cognito/Firebase), OAuth code-flow exchange

**Consequences:**

- T4.1 and T4.2 implement JWKS verification with in-process stubs.
- No third-party auth middleware added.

---

### Decision 5 — Security and compliance gates in CI

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
AC-011 requires OWASP Top-10 gating and TLS/encryption verification.
AC-012 requires WCAG 2.1 AA automated audit.

**Decision:**
Semgrep (OWASP ruleset) + Trivy for OWASP/dependency scanning; axe-core for
WCAG; Lighthouse CI for web performance (score ≥ 90).

**Alternatives considered:** Snyk, ZAP DAST, GitHub Advanced Security/CodeQL, Pa11y

**Consequences:**

- T5.3 adds a CI job for Semgrep + Trivy.
- T5.4 uses `npm run test:a11y` with axe-core only (no gradlew variant).
- Lighthouse CI gate added alongside axe-core for web performance.

---

### Decision 6 — Frontend surface

**Date:** 2026-05-19
**Status:** Confirmed

**Context:**
Spec mentioned both React (web) and Android Compose but tech-stack was
unpinned; plan had branching evidence lines for both.

**Decision:**
React web is the current-scope target. Android (Jetpack Compose) is planned
for a future track and is explicitly out of scope for this track.

**Alternatives considered:** Android-first (Jetpack Compose), Flutter/React Native, both in parallel

**Consequences:**

- T5.4 evidence uses `npm run test:a11y` only (gradlew variant removed).
- T5.5 rule targets 16px web font (not 16sp mobile).
- Compliance snapshot updated: Lighthouse CI replaces Android launch-time gate.
- Android track will re-derive its own tech decisions from this baseline.

## Version Compatibility Matrix

| Component       | Min Version | Max Version | Notes                          |
| --------------- | ----------- | ----------- | ------------------------------ |
| Python          | 3.11        | 3.13        | Backend runtime                |
| PostgreSQL      | 15          | 17          | Primary database               |
| Flyway          | 10.0        | 10.x        | Migration tooling              |
| React           | 18.0        | 18.x        | Web frontend                   |
| Node.js         | 20 (LTS)    | 22          | Frontend build tooling         |
| MinIO           | latest      | —           | S3-compatible test fixture     |
