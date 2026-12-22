#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${PROJECT_DIR}/logs"
TARGET="${1:-all}"
LINES="${2:-100}"

case "${TARGET}" in
    web)
        tail -n "${LINES}" -f "${LOG_DIR}/web.log"
        ;;
    scheduler|sched)
        tail -n "${LINES}" -f "${LOG_DIR}/scheduler.log"
        ;;
    all)
        tail -n "${LINES}" -f "${LOG_DIR}/web.log" "${LOG_DIR}/scheduler.log"
        ;;
    *)
        echo "Usage: $0 [web|scheduler|all] [lines]" >&2
        exit 1
        ;;
esac
