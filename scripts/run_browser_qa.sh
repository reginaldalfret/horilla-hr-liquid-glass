#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PW_VENV="/root/.venvs/horilla-playwright"
export PLAYWRIGHT_BROWSERS_PATH="/root/.cache/ms-playwright"

if [ ! -x "${PW_VENV}/bin/pytest" ]; then
    echo "ERROR: Isolated Playwright venv not found at ${PW_VENV}" >&2
    exit 1
fi

cd "${PROJECT_DIR}"
mkdir -p qa/playwright/artifacts

if [ "$#" -eq 0 ]; then
    set -- qa/playwright/
fi

"${PW_VENV}/bin/pytest" -v --browser chromium "$@" | tee qa/playwright/artifacts/last_run.log
exit "${PIPESTATUS[0]}"
