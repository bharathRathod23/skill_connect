# SkillConnect

A two-sided marketplace for skills & experiences — India's Urban Company for personal skill sessions.

## Project Structure

```
skill_connect/
├── backend/                # Python / FastAPI
│   ├── src/skillconnect/   # Application source
│   │   ├── onboarding/     # Auth, OTP, users
│   │   ├── listings/       # Skill listings & search
│   │   ├── booking/        # Availability & bookings
│   │   ├── payments/       # Payments, escrow, GST invoicing
│   │   ├── chat/           # In-app messaging
│   │   ├── reviews/        # Ratings & reviews
│   │   ├── trust/          # Reports, disputes, strikes
│   │   ├── revenue/        # Subscriptions, commission
│   │   └── app.py          # FastAPI app factory
│   ├── migrations/         # Flyway SQL migrations (V1–V8)
│   ├── tests/              # pytest test suite (34 tests)
│   ├── pyproject.toml
│   ├── conftest.py
│   └── docker-compose.yml
└── frontend/               # React / Vite
    ├── src/
    │   ├── pages/          # SearchPage, MyListings, CreateListing, etc.
    │   ├── components/     # AppShell (sidebar nav)
    │   └── api.js          # All API calls
    ├── package.json
    └── vite.config.js      # Proxies /api → localhost:8000
```

## Running locally

### Database (PostgreSQL via Docker)

```bash
cd backend
docker compose up -d postgres postgres_test   # dev DB :5432, test DB :5433
flyway -configFiles=flyway.conf migrate        # apply migrations V1..V9
```

> If another Postgres already owns port 5432 on your machine, remap the dev
> DB in a gitignored `docker-compose.override.yml` and point Flyway at it via
> `flyway.conf.local`, e.g. `flyway -configFiles=flyway.conf,flyway.conf.local migrate`.

The API uses Postgres when `SKILLCONNECT_DATABASE_URL` is set (put it in
`backend/.env`, which is gitignored) and falls back to in-memory repos when
unset. The same variable pointed at a managed Postgres (e.g. Supabase's
session-pooler URI) moves the app to the cloud with zero code changes:

```bash
SKILLCONNECT_DATABASE_URL=postgresql://skillconnect:skillconnect@localhost:5432/skillconnect
```

### Backend

```bash
cd backend
# Install dependencies (first time)
pip install -e ".[dev]"

# Start API server (OTP is always 654321 in sandbox mode)
SKILLCONNECT_SMS_BACKEND=fake uvicorn skillconnect.app:app \
  --reload --host 0.0.0.0 --port 8000 --app-dir src
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install        # first time only
npm run dev
```

App: http://localhost:5173

> The frontend proxies all `/api/*` requests to `http://localhost:8000` via Vite.

### Running tests

```bash
cd backend
PYTHONPATH=src python3 -m pytest tests/ -v
```

## Tech stack

| Layer | Technology |
|---|---|
| API | FastAPI 0.115, Python 3.11+ |
| Auth | SMS OTP (sandbox: 654321), JWT session tokens |
| DB | PostgreSQL + Flyway migrations |
| Payments | Razorpay (Orders API + HMAC-verified webhook); stub gateway in sandbox |
| Frontend | React 18, Vite, Ant Design |
| Tests | pytest, 119 passing tests |

## Payments configuration

| Env var | Purpose |
|---|---|
| `SKILLCONNECT_PAYMENT_BACKEND` | `razorpay` for the real gateway; unset/anything else = sandbox stub |
| `RAZORPAY_KEY_ID` / `RAZORPAY_KEY_SECRET` | API credentials (required when backend is `razorpay`; fails fast if missing) |
| `RAZORPAY_WEBHOOK_SECRET` | Secret for verifying `X-Razorpay-Signature` on `POST /api/v1/payments/webhook` (endpoint returns 503 until configured) |

Webhook events handled (idempotently): `payment.captured` → escrow + GST
invoice, `payment.failed` → failed, `refund.processed` → refunded.
`POST /api/v1/payments/initiate` is idempotent per booking — re-initiating an
existing non-failed payment returns the existing record (HTTP 200) instead of
double-charging.
