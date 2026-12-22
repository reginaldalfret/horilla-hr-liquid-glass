# Horilla HR — Fedora 45 WSL Local Development Setup

## Summary
Local development installation of **Horilla HR** (`2.0` branch, commit `88db5fc9a`) inside **Fedora Linux 45 (WSL2)** with native PostgreSQL 18, Valkey 9 (Fedora's Redis-compatible drop-in), Python 3.12 virtual environment, and single-instance APScheduler.

- **Application URL:** `http://localhost:8001` (also `http://127.0.0.1:8001`)
  - *Note:* Port `8000` on this Windows host is reserved by the pre-existing `DailyGurusPriceList` auto-start Windows service (`php.exe -S 127.0.0.1:8000`). Per user choice, that service was left untouched and Horilla is bound to port `8001`.
- **Project directory (Linux filesystem):** `/root/projects/horilla-hr` (`~/projects/horilla-hr`)
- **Virtual environment:** `./venv` (Python `3.12.16`)
- **Database:** PostgreSQL `18.3` (`horilla_db` / `horilla_user` on `127.0.0.1:5432`, `scram-sha-256`)
- **Cache:** Valkey `9.1.5` with `valkey-compat-redis` on `127.0.0.1:6379/0`

## Daily Operations
All management scripts work from any directory:

```bash
cd ~/projects/horilla-hr

# Start web server (port 8001) + single-instance background scheduler
./scripts/start.sh

# Check process, infrastructure, and /health/ status
./scripts/status.sh

# Follow logs (all | web | scheduler) [lines]
./scripts/logs.sh all 100

# Stop web server + scheduler gracefully (database data is preserved)
./scripts/stop.sh
```

To use a different port temporarily:
```bash
HORILLA_PORT=8002 ./scripts/start.sh
```

> **WSL2 Idle Shutdown Note:** WSL2 automatically stops a distribution when no foreground WSL session is attached. To keep Horilla reachable from Windows browsers, keep a Fedora WSL terminal open (or run a keep-alive WSL command).

## First-Run Administrator Initialization
Horilla uses a guarded web wizard rather than a pre-created superuser:
1. Retrieve your locally generated `DB_INIT_PASSWORD` privately inside Fedora WSL:
   ```bash
   grep '^DB_INIT_PASSWORD=' ~/projects/horilla-hr/.env
   ```
   *(Never commit or share `.env` or paste secrets into logs/reports.)*
2. Open `http://localhost:8001/initialize-database/` in your browser.
3. Enter `DB_INIT_PASSWORD` and click **Authenticate**.
4. Complete the 6-step wizard: **Authentication → Sign Up → Company → Department → Job Position → Register**.

## Environment Variables Configured (Names Only)
All values live in `.env` (`chmod 600`, ignored by `.gitignore:106`):
- `DJANGO_SETTINGS_MODULE`
- `SECRET_KEY` (generated, 64-char random)
- `DEBUG` (`True` for local development)
- `ALLOWED_HOSTS` (`localhost,127.0.0.1`)
- `CSRF_TRUSTED_ORIGINS` (`http://localhost:8001,http://127.0.0.1:8001`)
- `TIME_ZONE`
- `SECURE_SSL_REDIRECT` (`False`)
- `DB_INIT_PASSWORD` (generated)
- `DATABASE_URL` (PostgreSQL loopback URL)
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `DB_HOST`, `DB_PORT`
- `REDIS_PASSWORD` (empty; loopback-only)
- `REDIS_URL` (`redis://127.0.0.1:6379/0`)
