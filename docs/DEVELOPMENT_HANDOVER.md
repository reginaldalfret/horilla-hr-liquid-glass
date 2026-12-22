# Development Handover — Horilla HR (Fedora 45 WSL2)

## Environment Quick Reference
| Item | Value |
| --- | --- |
| Project Path | `/root/projects/horilla-hr` |
| Repo / Branch / Commit | `https://github.com/horilla/horilla-hr.git` / `2.0` / `88db5fc9a` |
| Local URL | `http://localhost:8001` (`HORILLA_PORT=8001`) |
| Python Venv | `./venv` (Python `3.12.16`) |
| Runtime DB Role | `horilla_user` (least privilege, **no `CREATEDB`**) |
| Test DB Role | `horilla_test_user` (separate role with `CREATEDB`, creds in `run/qa_test_db_role.json` `chmod 600`) |
| Cache | Valkey `9.1.5` (`redis://127.0.0.1:6379/0`) |
| Backup Snapshot | `backups/horilla_db_qa_snapshot.dump` (`chmod 600`) |

## Daily Dev Commands
```bash
cd /root/projects/horilla-hr

# Runtime lifecycle
./scripts/start.sh      # Web server (8001) + single-instance scheduler
./scripts/status.sh     # Process, DB/Valkey, and /health/ status
./scripts/logs.sh all   # Tail web + scheduler logs
./scripts/stop.sh       # Graceful stop (preserves DB)

# Run Django unit tests using dedicated test role (never elevates horilla_user)
TEST_PASS="$(python3.12 -c "import json; print(json.load(open('run/qa_test_db_role.json'))['password'])")"
source venv/bin/activate
DATABASE_URL="postgres://horilla_test_user:${TEST_PASS}@127.0.0.1:5432/horilla_db" \
  python manage.py test base.tests.test_initialize_database_guard --verbosity=2

# Backup & restore
su - postgres -c "pg_dump -Fc horilla_db" > backups/horilla_db_$(date +%Y%m%d_%H%M).dump
```

## Security & Secret Hygiene
- `.env`, `run/`, `backups/`, and `logs/` are excluded from Git (`.gitignore` + `.git/info/exclude`).
- `run/qa_admin.json`, `run/qa_employee.json`, `run/qa_test_db_role.json`, `.env`, and backup dumps are all `chmod 600`.
- `horilla_user` remains strictly least-privilege (`rolsuper=f, rolcreatedb=f`).
- PostgreSQL (`5432`) and Valkey (`6379`) bind to loopback only.
- `HORILLA_REGISTRATION=False` and `HORILLA_TELEMETRY=0` are set for local development.

## Unresolved Items & Recommendations
1. **QA Data Cleanup:** Review `docs/QA_TEST_DATA_INVENTORY.md` and approve Option A (keep admin/company) or Option B (reset to first-run wizard).
2. **Authenticated Visual Screenshots:** Install Playwright/Chromium locally if automated authenticated UI screenshots are desired in CI/local QA (never pass credentials to external prompts).
3. **Port 8000:** Reserved by Windows `DailyGurusPriceList` service; Horilla stays on `8001`.
4. **Upstream JS Warning (`DEF-001`):** Monitor `horilla/horilla-hr` `2.0` for `Accordion`/`gettext` `ReferenceError` on `/initialize-database/`.
