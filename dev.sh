#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"
QDRANT_STORAGE_DIR="$BACKEND_DIR/qdrant_storage"

BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"
QDRANT_PORT="${QDRANT_PORT:-6333}"

# Colors (disabled automatically when not a TTY)
if [[ -t 1 ]]; then
  BOLD=$'\033[1m'
  DIM=$'\033[2m'
  RED=$'\033[31m'
  GREEN=$'\033[32m'
  YELLOW=$'\033[33m'
  CYAN=$'\033[36m'
  MAGENTA=$'\033[35m'
  RESET=$'\033[0m'
else
  BOLD="" DIM="" RED="" GREEN="" YELLOW="" CYAN="" MAGENTA="" RESET=""
fi

BACKEND_PID=""
FRONTEND_PID=""
CLEANED_UP=0

port_in_use() {
  local port="$1"
  python3 - "$port" <<'PY'
import socket, sys
port = int(sys.argv[1])
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(0.5)
    sys.exit(0 if s.connect_ex(("127.0.0.1", port)) == 0 else 1)
PY
}

prefix_logs() {
  local tag="$1"
  local color="$2"
  while IFS= read -r line || [[ -n "$line" ]]; do
    printf "%s%s%s %s\n" "$color" "$tag" "$RESET" "$line"
  done
}

kill_tree() {
  local pid="$1"
  [[ -z "$pid" ]] && return 0
  if kill -0 "$pid" 2>/dev/null; then
    local children
    children="$(pgrep -P "$pid" 2>/dev/null || true)"
    for child in $children; do
      kill_tree "$child"
    done
    kill -TERM "$pid" 2>/dev/null || true
  fi
}

cleanup() {
  local exit_code=$?
  (( CLEANED_UP )) && return
  CLEANED_UP=1

  printf "\n%sShutting down Resume Lens...%s\n" "$YELLOW" "$RESET"
  kill_tree "$FRONTEND_PID"
  kill_tree "$BACKEND_PID"
  wait "$FRONTEND_PID" "$BACKEND_PID" 2>/dev/null || true
  printf "%sStopped cleanly.%s\n" "$DIM" "$RESET"
  exit "$exit_code"
}

trap cleanup INT TERM EXIT

# ------------------------------------------------------------------
# Preflight checks
# ------------------------------------------------------------------
BACKEND_PYTHON="$BACKEND_DIR/venv/bin/python"

if [[ ! -x "$BACKEND_PYTHON" ]]; then
  printf "%s[error]%s Backend virtualenv python not found at %s\n" "$RED" "$RESET" "$BACKEND_PYTHON"
  printf "Run:\n  cd backend && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt\n"
  exit 1
fi

if ! "$BACKEND_PYTHON" -c "import uvicorn" >/dev/null 2>&1; then
  printf "%s[error]%s uvicorn is not installed in %s\n" "$RED" "$RESET" "$BACKEND_DIR/venv"
  printf "Run:\n  %s -m pip install -r %s/requirements.txt\n" "$BACKEND_PYTHON" "$BACKEND_DIR"
  exit 1
fi

if [[ ! -d "$FRONTEND_DIR/node_modules" ]]; then
  printf "%s[error]%s Frontend dependencies missing (%s/node_modules).\n" "$RED" "$RESET" "$FRONTEND_DIR"
  printf "Run:\n  cd frontend && npm install\n"
  exit 1
fi

if port_in_use "$BACKEND_PORT"; then
  printf "%s[error]%s Port %s is already in use (backend).\n" "$RED" "$RESET" "$BACKEND_PORT"
  exit 1
fi

if port_in_use "$FRONTEND_PORT"; then
  printf "%s[error]%s Port %s is already in use (frontend).\n" "$RED" "$RESET" "$FRONTEND_PORT"
  exit 1
fi

# ------------------------------------------------------------------
# Ensure Qdrant is running (best-effort via Docker if available)
# ------------------------------------------------------------------
ensure_qdrant() {
  if port_in_use "$QDRANT_PORT"; then
    printf "%s[qdrant]%s   ready on http://localhost:%s\n" "$GREEN" "$RESET" "$QDRANT_PORT"
    return 0
  fi

  if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
    local existing=""
    for name in resumelens_qdrant careergpt_qdrant; do
      if docker ps -a --format '{{.Names}}' | grep -qx "$name"; then
        existing="$name"
        break
      fi
    done

    if [[ -n "$existing" ]]; then
      printf "%s[qdrant]%s   starting container '%s'...\n" "$YELLOW" "$RESET" "$existing"
      docker start "$existing" >/dev/null
    else
      printf "%s[qdrant]%s   launching container 'resumelens_qdrant'...\n" "$YELLOW" "$RESET"
      mkdir -p "$QDRANT_STORAGE_DIR"
      docker run -d \
        --name resumelens_qdrant \
        -p "${QDRANT_PORT}:6333" \
        -v "${QDRANT_STORAGE_DIR}:/qdrant/storage" \
        qdrant/qdrant:latest >/dev/null
    fi

    for _ in {1..20}; do
      if port_in_use "$QDRANT_PORT"; then
        printf "%s[qdrant]%s   ready on http://localhost:%s\n" "$GREEN" "$RESET" "$QDRANT_PORT"
        return 0
      fi
      sleep 0.5
    done
  fi

  printf "%s[qdrant]%s   not reachable on port %s (upload/search will fail until Qdrant is running)\n" "$YELLOW" "$RESET" "$QDRANT_PORT"
}

printf "\n%s==================================================%s\n" "$BOLD" "$RESET"
printf "%s  Resume Lens — Local Development%s\n" "$BOLD" "$RESET"
printf "%s==================================================%s\n" "$BOLD" "$RESET"

ensure_qdrant

printf "%s[backend]%s  http://localhost:%s  (docs: /docs)\n" "$CYAN" "$RESET" "$BACKEND_PORT"
printf "%s[frontend]%s http://localhost:%s\n" "$MAGENTA" "$RESET" "$FRONTEND_PORT"
printf "%sPress Ctrl+C to stop both services.%s\n\n" "$DIM" "$RESET"

# ------------------------------------------------------------------
# Launch backend & frontend
# ------------------------------------------------------------------
(
  cd "$BACKEND_DIR"
  export PYTHONUNBUFFERED=1
  exec "$BACKEND_PYTHON" -m uvicorn app.main:app \
    --reload \
    --host 0.0.0.0 \
    --port "$BACKEND_PORT"
) > >(prefix_logs "[backend] " "$CYAN") 2>&1 &
BACKEND_PID=$!

(
  cd "$FRONTEND_DIR"
  export FORCE_COLOR=1
  exec npm run dev -- --port "$FRONTEND_PORT"
) > >(prefix_logs "[frontend]" "$MAGENTA") 2>&1 &
FRONTEND_PID=$!

# Exit cleanly if either process dies unexpectedly
wait -n "$BACKEND_PID" "$FRONTEND_PID"
STATUS=$?
printf "\n%sA service exited unexpectedly (status %s).%s\n" "$RED" "$STATUS" "$RESET"
exit "$STATUS"
