# Troubleshooting Guide — Horilla HR on Fedora 45 WSL

## 1. Port 8000 Already in Use (`DailyGurusPriceList`)
On this host, `DailyGurusPriceList` (`C:\Services\DailyGurusPriceList\DailyGurusPriceList.exe`) runs automatically and spawns `php.exe -S 127.0.0.1:8000`. With WSL2 `networkingMode=mirrored`, port 8000 is shared between Windows and Fedora.
- **Resolution:** Horilla is configured to run on port `8001` (`http://localhost:8001`). Use `HORILLA_PORT=<port> ./scripts/start.sh` if another port is needed.

## 2. `http://localhost:8001` Unreachable After Idle Period
WSL2 automatically shuts down a distribution shortly after the last foreground `wsl` session exits.
- **Resolution:** Keep a Fedora WSL shell open, then run `./scripts/start.sh` if needed.

## 3. `postgresql` or `valkey` Not Running
```bash
systemctl status postgresql valkey
systemctl start postgresql valkey
redis-cli -h 127.0.0.1 -p 6379 ping   # expects PONG
pg_isready -h 127.0.0.1 -p 5432       # expects accepting connections
```

## 4. Python Version Error (`spacy` Requires `<3.15`)
Fedora 45 ships Python `3.15.0` as system default. Do **not** use system `python3` for `./venv`.
- Always use `./venv/bin/python` (created with `python3.12 -m venv venv`).

## 5. `redis` Package Not Found on Fedora 45
Fedora 45 replaces `redis` with `valkey` (and `valkey-compat-redis`, which provides `redis-cli`). Both are installed and running on `127.0.0.1:6379`.

## 6. `permission denied to create database` When Running Django Tests
`horilla_user` intentionally follows least-privilege and does not have `CREATEDB`. To run unit tests against PostgreSQL, create a separate test user/database with `CREATEDB` rather than elevating the app role permanently.

## 7. Duplicate Scheduler Prevention
Never run more than one `manage.py run_scheduler` process (HR jobs like payslip runs and backups are not idempotent). `./scripts/start.sh` checks for existing `run_scheduler` processes before launching.

## 8. `ReferenceError: Accordion/gettext is not defined` on `/initialize-database/`
Observed upstream in branch `2.0` (`88db5fc9a`) on the unauthenticated wizard page; does not block rendering or HTTP `200` responses.

## 9. Running Django Tests Without Elevating `horilla_user`
Use the separate `horilla_test_user` role (`CREATEDB`) with `--keepdb` to avoid re-running all migrations on subsequent runs:
```bash
TEST_PASS="$(python3.12 -c "import json; print(json.load(open('run/qa_test_db_role.json'))['password'])")"
source venv/bin/activate
DATABASE_URL="postgres://horilla_test_user:${TEST_PASS}@127.0.0.1:5432/horilla_db" \
  python manage.py test base.tests.test_initialize_database_guard --keepdb --verbosity=2
```
