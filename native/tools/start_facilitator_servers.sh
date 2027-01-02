#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

HOST="${HOST:-0.0.0.0}"
FACILITATOR_PORT="${FACILITATOR_PORT:-8080}"
MONITOR_PORT="${MONITOR_PORT:-8765}"
BATCH_START="${BATCH_START:-0}"
BATCH_END="${BATCH_END:-999999}"
LEASE_TIMEOUT_SEC="${LEASE_TIMEOUT_SEC:-300}"
LOG_DIR="${LOG_DIR:-data/logs}"
PID_DIR="${PID_DIR:-data/pids}"
STATE_PATH="${STATE_PATH:-data/facilitator_state.json}"

usage() {
  cat <<EOF
Usage: native/tools/start_facilitator_servers.sh [options]

Starts the distributed facilitator API and the read-only web monitor.

Options:
  --host HOST                  bind host (default: ${HOST})
  --facilitator-port PORT      facilitator port (default: ${FACILITATOR_PORT})
  --monitor-port PORT          web monitor port (default: ${MONITOR_PORT})
  --batch-start N              first batch id (default: ${BATCH_START})
  --batch-end N                last batch id (default: ${BATCH_END})
  --lease-timeout-sec N        facilitator lease timeout (default: ${LEASE_TIMEOUT_SEC})
  --state-path PATH            facilitator state file (default: ${STATE_PATH})
  --log-dir PATH               logs directory (default: ${LOG_DIR})
  --pid-dir PATH               pid directory (default: ${PID_DIR})
  --help                       show this message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --host) HOST="$2"; shift 2 ;;
    --facilitator-port) FACILITATOR_PORT="$2"; shift 2 ;;
    --monitor-port) MONITOR_PORT="$2"; shift 2 ;;
    --batch-start) BATCH_START="$2"; shift 2 ;;
    --batch-end) BATCH_END="$2"; shift 2 ;;
    --lease-timeout-sec) LEASE_TIMEOUT_SEC="$2"; shift 2 ;;
    --state-path) STATE_PATH="$2"; shift 2 ;;
    --log-dir) LOG_DIR="$2"; shift 2 ;;
    --pid-dir) PID_DIR="$2"; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

mkdir -p "$LOG_DIR" "$PID_DIR"

FACILITATOR_PID_FILE="$PID_DIR/facilitator.pid"
MONITOR_PID_FILE="$PID_DIR/web_monitor.pid"
FACILITATOR_LOG="$LOG_DIR/facilitator_server.log"
MONITOR_LOG="$LOG_DIR/web_monitor_server.log"

start_server() {
  local name="$1"; shift
  local pid_file="$1"; shift
  local log_file="$1"; shift

  if [[ -f "$pid_file" ]]; then
    local old_pid
    old_pid="$(cat "$pid_file" || true)"
    if [[ -n "$old_pid" ]] && kill -0 "$old_pid" 2>/dev/null; then
      echo "$name already running (pid=$old_pid)." >&2
      return 0
    fi
    rm -f "$pid_file"
  fi

  nohup "$@" >>"$log_file" 2>&1 &
  local pid=$!
  echo "$pid" > "$pid_file"
  echo "Started $name pid=$pid log=$log_file"
}

start_server \
  "facilitator" \
  "$FACILITATOR_PID_FILE" \
  "$FACILITATOR_LOG" \
  python3 native/tools/fto_distributed_facilitator.py \
    --host "$HOST" \
    --port "$FACILITATOR_PORT" \
    --batch-start "$BATCH_START" \
    --batch-end "$BATCH_END" \
    --lease-timeout-sec "$LEASE_TIMEOUT_SEC" \
    --state-path "$STATE_PATH"

start_server \
  "web_monitor" \
  "$MONITOR_PID_FILE" \
  "$MONITOR_LOG" \
  python3 native/tools/fto_web_monitor.py \
    --host "$HOST" \
    --port "$MONITOR_PORT"

cat <<EOF

Facilitator: http://${HOST}:${FACILITATOR_PORT}/
Monitor:     http://${HOST}:${MONITOR_PORT}/
Logs:        ${LOG_DIR}
PIDs:        ${PID_DIR}

EOF
