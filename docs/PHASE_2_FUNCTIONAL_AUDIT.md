# Phase 2 — Functional Audit (Horilla HR `2.0`)

## Verified Functional Surface (Populated with 100 Demo Employees)
All 18 major pages returned `HTTP 200` with zero server tracebacks and responsive local latency (`149 ms – 391 ms`):

| Module | Primary Routes Checked | Latency | Result | Notes |
| --- | --- | --- | --- | --- |
| Dashboard | `/dashboard/` | 195 ms | **PASS (HTTP)** | Populated with 102 employees, attendance, leave, recruitment stats |
| Employee Directory & Search | `/employee/employee-view/`, `?search=DEMO-0150` | 196–223 ms | **PASS (HTTP)** | Search filtering verified |
| Org Structure | `/settings/department-view/`, `/settings/job-position-view/` | <200 ms | **PASS (HTTP)** | 14 departments, 22 job positions |
| Attendance | `/attendance/dashboard/`, `/attendance/attendance-view/` | 203–274 ms | **PASS (HTTP)** | 2,881 rows across 90 days |
| Leave | `/leave/request-view/`, `/leave/type-view/` | 209 ms | **PASS (HTTP)** | 4 leave types, 301 allocations, 61 requests |
| Payroll | `/payroll/view-contract/`, `/payroll/view-payslip/` | 174–391 ms | **PASS (HTTP)** | 102 contracts, 30 draft payslips, **0 paid** |
| Recruitment | `/recruitment/dashboard/`, `/recruitment/candidate-view/` | 175–210 ms | **PASS (HTTP)** | 21 openings, 101 candidates (PDF validated) |
| Onboarding | `/onboarding/onboarding-view/` | 160 ms | **PASS (HTTP)** | 15 onboarding journeys |
| Offboarding | `/offboarding/offboarding-pipeline/` | 176 ms | **PASS (HTTP)** | 8 offboarding cases |
| Assets | `/asset/asset-category-view/` | 161 ms | **PASS (HTTP)** | 80 assets (50 assigned) |
| Helpdesk | `/helpdesk/ticket-view/` | 149 ms | **PASS (HTTP)** | 60 tickets + 60 comments |
| Performance (PMS) | `/pms/dashboard/` | 175 ms | **PASS (HTTP)** | 10 objectives, KRs, feedbacks |
| Projects | `/project/project-view/` | 173 ms | **PASS (HTTP)** | 12 projects, 36 tasks, 24 timesheets |
| Documents | `/employee/document-request-view/` | 266 ms | **PASS (HTTP)** | 3 requests, 15 PDF documents |
| Reports | `/report/employee-report/` | 198 ms | **PASS (HTTP)** | Loaded cleanly |

## Functional Observations
- Server-side model validations are strong (`Candidate.resume` enforces valid PDF; `Candidate.job_position_id` validates against `open_positions`; `Offboarding.title` enforces `max_length=20`).
- No real payments, external emails, WhatsApp, webhooks, or biometric device connections were triggered.
- Live DB-backed background scheduler (`manage.py run_scheduler`) runs cleanly as a single instance with 24 registered jobs.
