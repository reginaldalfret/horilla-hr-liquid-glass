#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RUN_DIR="${PROJECT_DIR}/run"
WEB_PID_FILE="${RUN_DIR}/web.pid"
SCHED_PID_FILE="${RUN_DIR}/scheduler.pid"

stop_service() {
    local name="$1"
    local pid_file="$2"
    if [ ! -f "${pid_file}" ]; then
        echo "${name}: not running (no PID file)."
        return 0
    fi
    local pid
    pid="$(cat "${pid_file}" 2>/dev/null || true)"
    if [ -z "${pid}" ] || ! kill -0 "${pid}" 2>/dev/null; then
        echo "${name}: stale PID file removed."
        rm -f "${pid_file}"
        return 0
    fi
    echo "Stopping ${name} (PID ${pid})..."
    kill -TERM "${pid}" 2>/dev/null || true
    for _ in $(seq 1 15); do
        if ! kill -0 "${pid}" 2>/dev/null; then
            break
        fi
        sleep 1
    done
    if kill -0 "${pid}" 2>/dev/null; then
        echo "Force stopping ${name} (PID ${pid})..."
        kill -KILL "${pid}" 2>/dev/null || true
    fi
    rm -f "${pid_file}"
    echo "${name}: stopped."
}

stop_service "Web server" "${WEB_PID_FILE}"
stop_service "Scheduler" "${SCHED_PID_FILE}"
