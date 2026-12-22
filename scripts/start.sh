#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_PY="${PROJECT_DIR}/venv/bin/python"
LOG_DIR="${PROJECT_DIR}/logs"
RUN_DIR="${PROJECT_DIR}/run"
WEB_PID_FILE="${RUN_DIR}/web.pid"
SCHED_PID_FILE="${RUN_DIR}/scheduler.pid"
WEB_LOG="${LOG_DIR}/web.log"
SCHED_LOG="${LOG_DIR}/scheduler.log"

mkdir -p "${LOG_DIR}" "${RUN_DIR}"

if [ ! -x "${VENV_PY}" ]; then
    echo "ERROR: Virtual environment python not found at ${VENV_PY}" >&2
    exit 1
fi

is_running() {
    local pid_file="$1"
    if [ -f "${pid_file}" ]; then
        local pid
        pid="$(cat "${pid_file}" 2>/dev/null || true)"
        if [ -n "${pid}" ] && kill -0 "${pid}" 2>/dev/null; then
            return 0
        fi
    fi
    return 1
}

cd "${PROJECT_DIR}"

# Start web server if not already running
if is_running "${WEB_PID_FILE}"; then
    echo "Web server already running (PID $(cat "${WEB_PID_FILE}"))."
else
    rm -f "${WEB_PID_FILE}"
    echo "Starting Horilla web server on 0.0.0.0:${HORILLA_PORT:-8001}..."
    nohup "${VENV_PY}" manage.py runserver "0.0.0.0:${HORILLA_PORT:-8001}" --noreload >> "${WEB_LOG}" 2>&1 < /dev/null &
    WEB_PID=$!
    echo "${WEB_PID}" > "${WEB_PID_FILE}"
    sleep 2
    if ! kill -0 "${WEB_PID}" 2>/dev/null; then
        echo "ERROR: Web server failed to start. Check ${WEB_LOG}" >&2
        rm -f "${WEB_PID_FILE}"
        exit 1
    fi
    echo "Web server started (PID ${WEB_PID})."
fi

# Enforce single scheduler instance
EXISTING_SCHED="$(pgrep -f "manage.py run_scheduler" || true)"
if is_running "${SCHED_PID_FILE}"; then
    echo "Scheduler already running (PID $(cat "${SCHED_PID_FILE}"))."
elif [ -n "${EXISTING_SCHED}" ]; then
    echo "WARNING: Existing run_scheduler process detected outside PID file (${EXISTING_SCHED}). Skipping start to avoid duplicates." >&2
else
    rm -f "${SCHED_PID_FILE}"
    echo "Starting Horilla background scheduler (single instance)..."
    nohup "${VENV_PY}" manage.py run_scheduler >> "${SCHED_LOG}" 2>&1 < /dev/null &
    SCHED_PID=$!
    echo "${SCHED_PID}" > "${SCHED_PID_FILE}"
    sleep 2
    if ! kill -0 "${SCHED_PID}" 2>/dev/null; then
        echo "ERROR: Scheduler failed to start. Check ${SCHED_LOG}" >&2
        rm -f "${SCHED_PID_FILE}"
        exit 1
    fi
    echo "Scheduler started (PID ${SCHED_PID})."
fi
