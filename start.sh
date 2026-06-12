#!/usr/bin/env bash
# SkillConnect dev launcher — database, migrations, backend API, frontend.
#
#   ./start.sh          start everything (Ctrl+C stops backend + frontend)
#
# Logs: .logs/backend.log and .logs/frontend.log
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
LOGS="$ROOT/.logs"
mkdir -p "$LOGS"

# ── helpers ───────────────────────────────────────────────────────────────────
say()  { printf "\033[1;35m[skillconnect]\033[0m %s\n" "$*"; }
fail() { printf "\033[1;31m[skillconnect]\033[0m %s\n" "$*" >&2; exit 1; }

# ── 0. preconditions ─────────────────────────────────────────────────────────
command -v docker >/dev/null || fail "Docker is required (start Docker Desktop)."
docker info >/dev/null 2>&1 || fail "Docker daemon not running — start Docker Desktop and retry."
[ -x "$ROOT/.venv/bin/python" ] || fail "Python venv missing — run: cd backend && make install"

# ── 1. database ──────────────────────────────────────────────────────────────
say "Starting Postgres containers…"
(cd "$BACKEND" && docker compose up -d postgres postgres_test >/dev/null)
for i in $(seq 1 30); do
  docker exec backend-postgres-1 pg_isready -U skillconnect >/dev/null 2>&1 && break
  sleep 1
done
docker exec backend-postgres-1 pg_isready -U skillconnect >/dev/null 2>&1 || fail "Postgres did not become ready."

# Dev DB host port: 5434 when the machine-specific override remaps it, else 5432.
DB_PORT=5432
[ -f "$BACKEND/docker-compose.override.yml" ] && grep -q '5434:5432' "$BACKEND/docker-compose.override.yml" && DB_PORT=5434

# ── 2. migrations ────────────────────────────────────────────────────────────
if command -v flyway >/dev/null; then
  say "Applying database migrations…"
  CONF="flyway.conf"
  [ -f "$BACKEND/flyway.conf.local" ] && CONF="flyway.conf,flyway.conf.local"
  (cd "$BACKEND" && flyway -configFiles="$CONF" migrate | grep -E "Migrating|Successfully|up to date" || true)
else
  say "WARNING: flyway not installed — skipping migrations (brew install flyway)."
fi

# ── 3. environment ───────────────────────────────────────────────────────────
# backend/.env wins; otherwise sandbox-friendly dev defaults.
if [ -f "$BACKEND/.env" ]; then
  say "Loading backend/.env"
  set -a; source "$BACKEND/.env"; set +a
fi
export SKILLCONNECT_DATABASE_URL="${SKILLCONNECT_DATABASE_URL:-postgresql://skillconnect:skillconnect@localhost:$DB_PORT/skillconnect}"
export SKILLCONNECT_SMS_BACKEND="${SKILLCONNECT_SMS_BACKEND:-fake}"
export SKILLCONNECT_JWT_SECRET="${SKILLCONNECT_JWT_SECRET:-local-dev-secret}"

# ── 4. stop any previous instances ───────────────────────────────────────────
pkill -f "uvicorn skillconnect.app:app" 2>/dev/null && say "Stopped previous backend." || true
if lsof -nP -iTCP:5173 -sTCP:LISTEN -t >/dev/null 2>&1; then
  kill "$(lsof -nP -iTCP:5173 -sTCP:LISTEN -t)" 2>/dev/null && say "Stopped previous frontend." || true
fi
sleep 1

# ── 5. backend ───────────────────────────────────────────────────────────────
say "Starting backend on http://localhost:8000 …"
(
  cd "$BACKEND"
  PYTHONPATH="$BACKEND/src" exec "$ROOT/.venv/bin/python" -m uvicorn skillconnect.app:app \
    --host 0.0.0.0 --port 8000
) >"$LOGS/backend.log" 2>&1 &
BACKEND_PID=$!

for i in $(seq 1 20); do
  curl -s -o /dev/null localhost:8000/health && break
  sleep 1
done
curl -s localhost:8000/health | grep -q '"ok"' || fail "Backend failed to start — see .logs/backend.log"

# ── 6. frontend ──────────────────────────────────────────────────────────────
[ -d "$FRONTEND/node_modules" ] || (say "Installing frontend dependencies…" && cd "$FRONTEND" && npm install)
say "Starting frontend on http://localhost:5173 …"
(cd "$FRONTEND" && exec npm run dev -- --host 0.0.0.0) >"$LOGS/frontend.log" 2>&1 &
FRONTEND_PID=$!

for i in $(seq 1 20); do
  curl -s -o /dev/null localhost:5173 && break
  sleep 1
done

# ── 7. ready ─────────────────────────────────────────────────────────────────
echo
# LAN address so others on the same network can use the app
LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}' || true)"

say "✅ SkillConnect is running"
say "   App:      http://localhost:5173   (sandbox OTP: 654321)"
if [ -n "$LAN_IP" ]; then
  say "   On LAN:   http://$LAN_IP:5173   (share with people on your network)"
fi
say "   API:      http://localhost:8000   (docs: /docs, health: /health)"
say "   Postgres: localhost:$DB_PORT (skillconnect/skillconnect)"
say "   Logs:     .logs/backend.log · .logs/frontend.log"
say "Press Ctrl+C to stop."

cleanup() {
  echo
  say "Stopping…"
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
  say "Stopped. (Postgres containers keep running — 'cd backend && docker compose down' to stop them.)"
}
trap cleanup INT TERM

wait
