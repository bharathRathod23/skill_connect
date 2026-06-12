#!/usr/bin/env bash
# SkillConnect dev stopper — counterpart of start.sh.
#
#   ./stop.sh         stop backend + frontend (Postgres containers keep running)
#   ./stop.sh --all   also stop the Postgres/MinIO Docker containers
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
say() { printf "\033[1;35m[skillconnect]\033[0m %s\n" "$*"; }

# ── backend (uvicorn) ─────────────────────────────────────────────────────────
if pkill -f "uvicorn skillconnect.app:app" 2>/dev/null; then
  say "Backend stopped."
else
  say "Backend was not running."
fi

# ── frontend (vite on :5173) ─────────────────────────────────────────────────
FRONTEND_PIDS="$(lsof -nP -iTCP:5173 -sTCP:LISTEN -t 2>/dev/null || true)"
if [ -n "$FRONTEND_PIDS" ]; then
  kill $FRONTEND_PIDS 2>/dev/null
  say "Frontend stopped."
else
  say "Frontend was not running."
fi

# ── optional: database containers ────────────────────────────────────────────
if [ "${1:-}" = "--all" ]; then
  say "Stopping Docker containers…"
  (cd "$ROOT/backend" && docker compose down >/dev/null 2>&1) \
    && say "Containers stopped (data volumes preserved)." \
    || say "Could not stop containers (is Docker running?)."
else
  say "Postgres containers left running — use './stop.sh --all' to stop them too."
fi

say "Done."
