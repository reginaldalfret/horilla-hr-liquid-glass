#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RUN_DIR="${PROJECT_DIR}/run"
EXIT_CODE=0

check_pid() {
    local name="$1"
    local pid_file="$2"
    if [ -f "${pid_file}" ]; then
        local pid
        pid="$(cat "${pid_file}" 2>/dev/null || true)"
        if [ -n "${pid}" ] && kill -0 "${pid}" 2>/dev/null; then
            echo "${name}: RUNNING (PID ${pid})"
            return 0
        fi
    fi
    echo "${name}: STOPPED"
    EXIT_CODE=1
    return 0
}

echo "=== Horilla HR Process Status ==="
check_pid "Web server" "${RUN_DIR}/web.pid"
check_pid "Scheduler" "${RUN_DIR}/scheduler.pid"

SCHED_COUNT="$(pgrep -fc "manage.py run_scheduler" || true)"
echo "Active run_scheduler processes: ${SCHED_COUNT}"
if [ "${SCHED_COUNT}" -gt 1 ]; then
    echo "WARNING: Multiple scheduler instances detected!" >&2
    EXIT_CODE=1
fi

echo "=== Infrastructure Services ==="
echo "postgresql: $(systemctl is-active postgresql 2>/dev/null || echo unknown)"
echo "valkey (redis): $(systemctl is-active valkey 2>/dev/null || echo unknown)"

echo "=== HTTP Health Check ==="
if curl -fsS --max-time 5 http://127.0.0.1:${HORILLA_PORT:-8001}/health/ >/dev/null 2>&1; then
    echo "http://127.0.0.1:${HORILLA_PORT:-8001}/health/: OK"
else
    echo "http://127.0.0.1:${HORILLA_PORT:-8001}/health/: UNAVAILABLE"
    EXIT_CODE=1
fi

exit "${EXIT_CODE}"
