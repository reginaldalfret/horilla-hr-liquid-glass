# Authenticated UI & Asset QA Report — Horilla HR `2.0`

## Testing Scope & Credential Safety Note
- **Environment:** `http://localhost:8001` (Fedora 45 WSL2, PostgreSQL 18.3, Valkey 9.1.5)
- **Credential Policy:** Per security rules, QA credentials were **never** placed in browser automation prompts, screenshots, reports, or terminal logs.
- **Visual Browser Screenshot Limitation:** Neither `chromium` nor `playwright` is installed in the Fedora WSL environment, and credentials were withheld from the cloud/built-in browser subagent. Therefore:
  - **All 20 authenticated pages** were verified via real authenticated HTTP sessions (verifying `HTTP 200`, final URL, absence of Django tracebacks, full HTML response, and **every referenced `/static/` CSS/JS/image/font asset** returning `< 400`).
  - **Interactive rendered visual screenshots & console-error checks** were completed on the unauthenticated surfaces (`/initialize-database/` pre-setup wizard, `/login/` desktop `1440×900`, `/login/` mobile `390×844`).
  - Authenticated visual screenshots of the 20 pages remain **PENDING USER/LOCAL PLAYWRIGHT VERIFICATION** and are **not** falsely marked as visually screenshotted.

## 20-Page Authenticated Route & Static Asset Matrix

| ID | Page | Path | HTTP | Final Path | HTML Size | Static Refs | Broken Assets | HTTP/Asset Status | Visual Screenshot |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `UI-01` | HR Administrator Dashboard | `/dashboard/` | `200` | `/dashboard/` | 444,912 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-02` | Employee Directory | `/employee/employee-view/` | `200` | `/employee/employee-view/` | 261,103 B | 72 | 0 | **PASS** | Pending local browser |
| `UI-03` | Employee Profile | `/employee/employee-view/2/` | `200` | `/employee/employee-view/2/` | 248,578 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-04` | Department Management | `/settings/department-view/` | `200` | `/settings/department-view/` | 326,123 B | 69 | 0 | **PASS** | Pending local browser |
| `UI-05` | Job Position Management | `/settings/job-position-view/` | `200` | `/settings/job-position-view/` | 326,570 B | 69 | 0 | **PASS** | Pending local browser |
| `UI-06` | Attendance Dashboard | `/attendance/dashboard/` | `200` | `/attendance/dashboard/` | 392,434 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-07` | Leave Management | `/leave/request-view/` | `200` | `/leave/request-view/` | 261,438 B | 70 | 0 | **PASS** | Pending local browser |
| `UI-08` | Leave Approval Interface | `/leave/request-view/?status=requested` | `200` | `/leave/request-view/?status=requested` | 261,475 B | 70 | 0 | **PASS** | Pending local browser |
| `UI-09` | Payroll Dashboard | `/payroll/view-contract/` | `200` | `/payroll/view-contract/` | 246,708 B | 70 | 0 | **PASS** | Pending local browser |
| `UI-10` | Recruitment Dashboard | `/recruitment/dashboard/` | `200` | `/recruitment/dashboard/` | 331,500 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-11` | Candidate Management | `/recruitment/candidate-view/` | `200` | `/recruitment/candidate-view/` | 257,779 B | 70 | 0 | **PASS** | Pending local browser |
| `UI-12` | Onboarding | `/onboarding/onboarding-view/` | `200` | `/onboarding/onboarding-view/` | 247,783 B | 69 | 0 | **PASS** | Pending local browser |
| `UI-13` | Asset Management | `/asset/asset-category-view/` | `200` | `/asset/asset-category-view/` | 237,524 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-14` | Helpdesk | `/helpdesk/ticket-view/` | `200` | `/helpdesk/ticket-view/` | 243,202 B | 70 | 0 | **PASS** | Pending local browser |
| `UI-15` | Performance Management | `/pms/dashboard-view/` | `200` | `/pms/dashboard/` | 314,589 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-16` | Project Management | `/project/project-view/` | `200` | `/project/project-view/` | 239,202 B | 71 | 0 | **PASS** | Pending local browser |
| `UI-17` | Document Management | `/employee/document-request-view/` | `200` | `/employee/document-request-view/` | 237,436 B | 69 | 0 | **PASS** | Pending local browser |
| `UI-18` | Reports | `/report/employee-report/` | `200` | `/report/employee-report/` | 320,497 B | 77 | 0 | **PASS** | Pending local browser |
| `UI-19` | Organization Configuration | `/settings/company-view/` | `200` | `/settings/company-view/` | 326,079 B | 69 | 0 | **PASS** | Pending local browser |
| `UI-20` | User Permissions | `/settings/employee-permission-assign/` | `200` | `/settings/user-group-view/?tab=permissions` | 328,660 B | 70 | 0 | **PASS** | Pending local browser |

- **Total unique `/static/` assets verified:** `92` (`0` broken / `404` / `500` responses)
- **Server tracebacks detected:** `0`

## Session Security Results
- `SESSION_COOKIE_AGE`: `43200` s (12 hours)
- `SESSION_COOKIE_HTTPONLY`: `True`
- `SESSION_COOKIE_SAMESITE`: `Lax`
- `SESSION_EXPIRE_AT_BROWSER_CLOSE`: `False`
- `CSRF_COOKIE_HTTPONLY`: `False` (standard Django default for AJAX/HTMX CSRF reads)
- All security checks passed (`SEC-UNAUTH-*`, `SEC-CSRF` `403`, `SEC-BADCREDS`, `SEC-LOGIN`, `SEC-ADM-ROUTE`, `SEC-EXPIRE` `302 -> /login/`, `SEC-LOGOUT` DB session deletion + `302`).

## Known UI Defects
- `DEF-001` (Low, Upstream): Console `ReferenceError: Accordion is not defined` (`web.frontend.min.js:28008`) and `ReferenceError: gettext is not defined` (`index.js:4`) on pre-setup `/initialize-database/`.
