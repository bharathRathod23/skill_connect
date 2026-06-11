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
| Payments | Stub gateway (swap in Razorpay for production) |
| Frontend | React 18, Vite, Ant Design |
| Tests | pytest, 34 passing tests |
