# Local Test & Verification Report

## Automated Checks
| Check | Result | Details |
| --- | --- | --- |
| `pip check` | PASS | No broken requirements found |
| Django DB Engine Probe | PASS | `django.db.backends.postgresql` (`horilla_db`, `horilla_user`) |
| Django Cache Probe (Valkey/Redis) | PASS | `django_redis.cache.RedisCache` set/get/delete succeeded |
| `python manage.py check` | PASS | System check identified no issues (0 silenced) |
| `python manage.py migrate --noinput` | PASS | All migrations applied cleanly |
| `python manage.py compilemessages` | PASS | Translation catalogs compiled |
| `python manage.py collectstatic --noinput` | PASS | 5,338 static files copied, 5,010 post-processed |
| `python manage.py check --deploy` | WARN (Expected) | 6 standard local-dev warnings (`DEBUG=True`, non-HTTPS cookies/HSTS/SSL redirect, `X_FRAME_OPTIONS`) |
| `GET /health/` (WSL & Windows) | PASS | `HTTP 200` `{"status": "ok", "product": "horilla", "api": 1}` |
| `GET /ready/` (WSL & Windows) | PASS | `HTTP 200` `{"status": "ok", "database": "ok", "cache": "ok", "scheduler": "ok"}` |
| `GET /` | PASS | `HTTP 302` → `/login/?next=/` |
| `GET /login/` | PASS | `HTTP 200` |
| `GET /initialize-database/` | PASS | `HTTP 200` |
| Scheduler Process Count | PASS | Exactly 1 active `manage.py run_scheduler` process; jobs registered |
| `base.tests.test_initialize_database_guard` | BLOCKED (Expected) | `permission denied to create database` because `horilla_user` intentionally lacks `CREATEDB` privilege |

## Browser Acceptance Testing (Windows → `http://localhost:8001`)
Verified via automated browser inspection against the live Horilla server:

### 1. Login Screen (`http://localhost:8001/login/?next=/`)
- Status: **PASS** (`HTTP 200 OK`, title: `Login - Horilla Dashboard`)
- All **17/17** network requests returned `200 OK` (0 404/500 errors).
- CSS, JS, images, SVGs, and Ionicons loaded cleanly.
- Console errors: **None**.

### 2. First-Run Database Initialization (`http://localhost:8001/initialize-database/`)
- Status: **PASS** (`HTTP 200 OK`, 6-step wizard rendered cleanly)
- All **24/24** network requests returned `200 OK` (0 404/500 errors).
- Local static assets, fonts, and CDN scripts loaded cleanly.
- Visible fields: `Password` (required, visibility toggle), `Authenticate` button (not submitted).
- Minor upstream console errors noted (non-blocking, upstream source untouched):
  - `Uncaught ReferenceError: Accordion is not defined` (`web.frontend.min.js:28008`)
  - `Uncaught ReferenceError: gettext is not defined` (`index.js:4`)

## Known / Outstanding Items
1. **Manual first-run setup required:** Enter `DB_INIT_PASSWORD` at `http://localhost:8001/initialize-database/` to create the first administrator account.
2. **Optional face-recognition models:** Not downloaded during setup; run `python manage.py download_face_models` if face detection attendance is needed.
3. **Port 8000 conflict:** Occupied by Windows service `DailyGurusPriceList`; Horilla uses `8001`.
4. **Django test runner DB permission:** `horilla_user` lacks `CREATEDB` by design (least privilege). Running `manage.py test` against PostgreSQL requires either a dedicated test role or temporary `CREATEDB` grant.

## Update — Separate Test DB Role & Init Guard Test
- Created separate role `horilla_test_user` (`CREATEDB`, credentials in `run/qa_test_db_role.json`, `chmod 600`, ignored via `.git/info/exclude`).
- `horilla_user` remains strictly least-privilege (`rolsuper=f, rolcreatedb=f`).
- `base.tests.test_initialize_database_guard` (via `horilla_test_user`): **PASS — Ran 4 tests in 3.020s — OK**.
- Authenticated 20-page HTTP & static asset audit: **20/20 HTTP 200 OK**, `92` unique `/static/` assets verified, `0` broken.
- Session security checks (`SEC-UNAUTH-*`, `SEC-CSRF`, `SEC-BADCREDS`, `SEC-LOGIN`, `SEC-ADM-ROUTE`, `SEC-EXPIRE`, `SEC-LOGOUT`): **ALL PASS**.
