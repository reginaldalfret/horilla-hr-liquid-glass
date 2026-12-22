# Horilla HR — Isolated Playwright Browser QA Suite

Uses the isolated Python 3.12 environment at `/root/.venvs/horilla-playwright` and browser cache at `/root/.cache/ms-playwright`.

## Run
```bash
./scripts/run_browser_qa.sh
# Or specific tests:
./scripts/run_browser_qa.sh qa/playwright/test_health.py qa/playwright/test_login.py
```

Screenshots & reports are written to `qa/playwright/artifacts/` (excluded from Git).
Credentials are **never** hardcoded in these scripts.
