# Demo Feature Acceptance & Performance Report (102 Employees)

## Role Login & Boundary Checks (8/8 PASS)
All 8 demo role accounts logged in cleanly via `POST /login/` (`HTTP 200`, non-login URL) and were denied access to `/settings/employee-permission-assign/` (`admin_perms_denied=True`).

## Admin Page Load & Performance Timings
| Module / Page | Path | HTTP | Load Time | HTML Size | Status |
| --- | --- | --- | --- | --- | --- |
| Dashboard | `/dashboard/` | `200` | 195 ms | 445 KB | **PASS** |
| Employee Directory | `/employee/employee-view/` | `200` | 196 ms | 261 KB | **PASS** |
| Employee Search (`DEMO-0150`) | `/employee/employee-view/?search=DEMO-0150` | `200` | 223 ms | 261 KB | **PASS** |
| Attendance Dashboard | `/attendance/dashboard/` | `200` | 203 ms | 392 KB | **PASS** |
| Attendance View | `/attendance/attendance-view/` | `200` | 274 ms | 247 KB | **PASS** |
| Leave Requests | `/leave/request-view/` | `200` | 209 ms | 261 KB | **PASS** |
| Payroll Contracts | `/payroll/view-contract/` | `200` | 174 ms | 247 KB | **PASS** |
| Payroll Payslips | `/payroll/view-payslip/` | `200` | 391 ms | 305 KB | **PASS** |
| Recruitment Dashboard | `/recruitment/dashboard/` | `200` | 210 ms | 332 KB | **PASS** |
| Candidate View | `/recruitment/candidate-view/` | `200` | 175 ms | 258 KB | **PASS** |
| Onboarding | `/onboarding/onboarding-view/` | `200` | 160 ms | 248 KB | **PASS** |
| Offboarding | `/offboarding/offboarding-pipeline/` | `200` | 176 ms | 247 KB | **PASS** |
| Assets | `/asset/asset-category-view/` | `200` | 161 ms | 238 KB | **PASS** |
| Helpdesk Tickets | `/helpdesk/ticket-view/` | `200` | 149 ms | 243 KB | **PASS** |
| PMS Dashboard | `/pms/dashboard/` | `200` | 175 ms | 315 KB | **PASS** |
| Projects | `/project/project-view/` | `200` | 173 ms | 239 KB | **PASS** |
| Documents | `/employee/document-request-view/` | `200` | 266 ms | 237 KB | **PASS** |
| Reports | `/report/employee-report/` | `200` | 198 ms | 320 KB | **PASS** |

All 18 major pages loaded under **400 ms** with zero errors or tracebacks.
*Note:* Visual authenticated chart screenshots were not captured via Playwright (not installed in WSL; credentials kept out of browser automation prompts). You can inspect the populated dashboard charts directly in your open browser tab at `http://localhost:8001/dashboard/`.
