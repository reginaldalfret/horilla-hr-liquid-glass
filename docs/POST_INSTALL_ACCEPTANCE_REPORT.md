# Horilla HR — Post-Installation Acceptance Testing Report

## Environment Summary
- **Environment:** Fedora Linux 45 (WSL2), Kernel `6.18.33.1-microsoft-standard-WSL2+`
- **Repository:** `/root/projects/horilla-hr`
- **Branch / Commit:** `2.0` (`88db5fc9a`)
- **Application URL:** `http://localhost:8001` (port `8000` held by Windows `DailyGurusPriceList` service)
- **Database:** PostgreSQL `18.3` (`horilla_db` / `horilla_user`, loopback only)
- **Cache:** Valkey `9.1.5` (`valkey-compat-redis`, loopback only)
- **Upstream Source Code Modified:** No
- **Test Data Policy:** Synthetic QA records only (`QA Test Corp`, `qa.admin@example.test`, `qa.employee@example.test`, `qa.candidate@example.test`). No real employee data or real payments.
- **Local Config Adjustment for QA:** Added `HORILLA_REGISTRATION=False` and `HORILLA_TELEMETRY=0` to `.env` (`chmod 600`) so local QA testing does not send fake registration/telemetry data externally.

## Test Results Matrix

| Test ID | Area | Verification | Method | Result | Evidence / Notes |
| --- | --- | --- | --- | --- | --- |
| `INIT-01` | Initialization Guard | Wrong `DB_INIT_PASSWORD` rejected | HTTP POST | **PASS** | Did not advance to user signup; stayed on `/login/?next=/` |
| `INIT-02a` | Admin Initialization | Create disposable QA superuser via official wizard | HTTP HTMX POST | **PASS** | Created `qa.admin@example.test` (badge `QA-0001`), HTTP `200` |
| `INIT-02b` | Company Setup | Create `QA Test Corp` via official wizard | HTTP HTMX POST | **PASS** | `company_id=1`, HTTP `200` |
| `INIT-02c` | Department Setup | Create `QA Engineering` via official wizard | HTTP HTMX POST | **PASS** | `dept_id=1`, HTTP `200` |
| `INIT-02d` | Job Position Setup | Create `QA Analyst` via official wizard | HTTP HTMX POST | **PASS** | `jp_id=1`, HTTP `200` |
| `INIT-03` | Post-Setup Lockout | `/initialize-database/` redirects after setup | HTTP & Browser | **PASS** | `302 -> /login/`; wizard buttons hidden, `Forgot Password ?` shown |
| `AUTH-01` | Admin Login | Valid credentials establish session | HTTP POST | **PASS** | Landed on `/dashboard/` (`HTTP 200`) |
| `AUTH-02` | Logout & Session | Logout invalidates session cookie | HTTP GET | **PASS** | Protected routes return `302 -> /login/?next=...` after logout |
| `AUTH-03` | Invalid Login | Wrong password rejected | HTTP POST | **PASS** | Returned `HTTP 302` back to login; no session granted |
| `DASH-01` | Dashboard Rendering | Authenticated `/dashboard/` loads | HTTP GET | **PASS (HTTP)** | `HTTP 200 OK` on `/dashboard/` (visual screenshot of authenticated dashboard **not** captured in browser subagent; credentials withheld from subagent) |
| `EMP-CRUD` | Employee Create/Edit | Create non-admin QA employee, edit last name, view profile | ORM + HTTP | **PASS** | `emp_id=2` (`QA Tester Edited`), `/employee/employee-view/2/` → `HTTP 200` containing edited name |
| `ORG-CRUD` | Department Management | Create & edit department | ORM + HTTP | **PASS** | `dept_id=2` (`QA Operations Edited`), `/settings/department-view/` → `HTTP 200` |
| `JP-CRUD` | Job Position Management | Create & edit job position | ORM + HTTP | **PASS** | `jp_id=2` (`QA Lead Edited`), `/settings/job-position-view/` → `HTTP 200` |
| `ATT-01` | Attendance | Create attendance record & load attendance view | ORM + HTTP | **PASS** | `att_id=1` (`08:30` worked), `/attendance/attendance-view/` → `HTTP 200` |
| `LV-WF` | Leave Workflow | Create leave type, allocate days, submit & approve request | ORM + HTTP | **PASS** | `lr_id=1` (`status="approved"`), `/leave/type-view/` and `/leave/request-view/` → `HTTP 200` |
| `PAY-INSPECT` | Payroll Config | Inspect contracts, allowances, deductions, payslip page (no payments) | HTTP GET | **PASS** | `/payroll/view-contract/`, `view-allowance/`, `view-deduction/`, `view-payslip/` → `HTTP 200`; `contracts=2, allowances=6, deductions=5` |
| `REC-01` | Recruitment | Create opening, attach `open_positions`, create stage & candidate | ORM + HTTP | **PASS** | `rec_id=1`, `cand_id=1`; `/recruitment/recruitment-view/` & `candidate-view/` → `HTTP 200`. Verified server validates candidate `job_position_id` against `open_positions`. |
| `ONB-01` | Onboarding | Load onboarding pipeline view | HTTP GET | **PASS** | `/onboarding/onboarding-view/` → `HTTP 200` (full candidate-to-employee onboarding conversion UI flow **not** tested) |
| `RBAC-LOGIN` | Non-Admin Role | Non-admin employee login lands on employee dashboard | HTTP POST | **PASS** | Redirected to `/my-dashboard/` (not admin `/dashboard/`) |
| `RBAC-PERM` | Permission Restriction | Non-admin blocked from permission assignment settings | HTTP GET | **PASS** | `/settings/employee-permission-assign/` redirected back to `/my-dashboard/` |
| `RBAC-DEPT` | Admin Settings Restriction | Non-admin blocked from department admin view | HTTP GET | **PASS** | `/settings/department-view/` → `302 -> /` |
| `RBAC-PAY` | Payroll Restriction | Non-admin blocked from payroll contract view | HTTP GET | **PASS** | `/payroll/view-contract/` → `302 -> /` |
| `SCHED-01` | Scheduler Operation | Verify single active `run_scheduler` & recent executions | Process + ORM | **PASS** | `1` active process, `24` registered jobs, `261+` executions (latest: `Executed`) |
| `PERSIST-01` | Restart Persistence | Stop & restart app via `scripts/stop.sh` / `start.sh` | Process + ORM | **PASS** | Identical counts before and after restart: `users=2, companies=1, departments=2, job_positions=2, employees=2, attendance=1, leave_requests=1, recruitments=1, candidates=1` |
| `RESP-01` | Desktop Layout (`1440×900`) | Post-setup `/initialize-database/` → `/login/` visual & asset check | Browser | **PASS** | `14/14` requests `200 OK`, `0` console errors, clean centered layout |
| `RESP-02` | Mobile Layout (`390×844`) | `/login/` mobile viewport overflow & readability check | Browser | **PASS** | `14/14` requests `200 OK`, `0` console errors, `0` overflowing elements (`minLeft=0`, `maxRight=390.4px` subpixel rounding) |
| `SESS-EXP` | Session Expiration | Automatic idle timeout expiration | — | **NOT TESTED** | Default Django session age exceeds test window; manual logout invalidation (`AUTH-02`) passed |
| `UI-AUTH-VIS` | Authenticated UI Screenshots | Visual rendering of authenticated dashboard/tables on desktop & mobile | — | **NOT TESTED** | Credentials intentionally withheld from browser subagent; routes verified via HTTP `200` |

## Defects Recorded

| ID | Severity | Area | Description | Repro / Evidence | Recommendation |
| --- | --- | --- | --- | --- | --- |
| `DEF-001` | Low (Upstream) | Init Wizard JS | Two `ReferenceError`s in browser console on `/initialize-database/`: `Accordion is not defined` (`web.frontend.min.js:28008`) and `gettext is not defined` (`index.js:4`) | Observed during pre-setup browser load of `/initialize-database/` (did not block HTTP `200` or wizard submission) | Track upstream in `horilla/horilla-hr` `2.0`; no local patch applied |
| `DEF-002` | Info (Environment) | Host Port 8000 | Pre-existing Windows service `DailyGurusPriceList` auto-respawns `php.exe` on `127.0.0.1:8000`, colliding with WSL2 mirrored networking | `Get-NetTCPConnection -LocalPort 8000` | Keep Horilla on port `8001` (already configured in `.env` and `scripts/*.sh`) |
| `DEF-003` | Info (UX/Docs) | Post-Setup Registration Gate | Fresh `2.0` installs redirect all authenticated pages to `/registration/` until completed or `HORILLA_REGISTRATION=False` is set | Observed in Pass A before setting `HORILLA_REGISTRATION=False` | Keep `HORILLA_REGISTRATION=False` for local dev/QA instances |
| `DEF-004` | Info (Testing) | Least-Privilege DB Role | `horilla_user` lacks `CREATEDB`, so `manage.py test` against PostgreSQL reports `permission denied to create database` | Observed running `base.tests.test_initialize_database_guard` | Use a dedicated test DB role with `CREATEDB` when running full Django unit tests; do not elevate app role |

## Screenshots & Browser Evidence
- Pre-setup initialization wizard (`http://localhost:8001/initialize-database/`): captured at `C:/Users/ASUS/.gemini/antigravity/brain/1c6e1360-d500-47c4-be0d-9f604e6ac529/browser_evidence/23ebc62a-7846-49df-a08f-d51f9dc26afa/final_step_14.png`
- Post-setup desktop (`1440×900`) and mobile (`390×844`) login checks completed cleanly inside the browser subagent sandbox (`step_20_shot_1.png`, `step_22_shot_1.png`); host-level image export is withheld on login pages.

## Cleanup / Next Steps
- Disposable QA credentials are stored locally only in `/root/projects/horilla-hr/run/qa_admin.json` and `run/qa_employee.json` (`chmod 600`, not printed in any report).
- When finished reviewing QA test data, you can either continue using this local dev database or reset/replace the QA accounts inside Horilla.

## Post-QA Update (Final Verification)
- **`SEC-EXPIRE` (Session Expiration):** **PASS** — Simulated expired DB `Session` (`expire_date` in the past) was rejected and redirected `302 -> /login/?next=/dashboard/`.
- **`SEC-CSRF` (CSRF Protection):** **PASS** — `POST /login/` without CSRF token returned `HTTP 403`.
- **`INIT-GUARD-UNIT` (`base.tests.test_initialize_database_guard`):** **PASS** — Ran **4/4 tests in 3.020s — OK** using separate `horilla_test_user` role (`CREATEDB`), leaving `horilla_user` least-privilege.
- **20-Page Authenticated Asset Audit:** See `docs/AUTHENTICATED_UI_QA_REPORT.md` (`20/20` pages `HTTP 200`, `92/92` unique `/static/` assets OK, `0` broken).
- **Backup Snapshot:** `/root/projects/horilla-hr/backups/horilla_db_qa_snapshot.dump` (`4.7M`, `chmod 600`).
- **QA Data Status:** Preserved intact pending user approval of `docs/QA_TEST_DATA_INVENTORY.md`.
