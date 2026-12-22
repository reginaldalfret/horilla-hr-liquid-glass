# Phase 2 — 8-Role Access & Permission Exploration

Measured live against `http://localhost:8001` across 18 routes for all 8 demo role accounts (`is_superuser=False`).

| Route | HR Mgr | Dept Mgr | Team Lead | Employee | Payroll Off. | Recruiter | Asset Mgr | Helpdesk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Landing | `/dashboard/` | `/dashboard/` | `/dashboard/` | `/dashboard/` | `/dashboard/` | `/dashboard/` | `/dashboard/` | `/dashboard/` |
| `dashboard` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `employees` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `departments` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `attendance` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `leave` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `payroll` (contracts) | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `payslips` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `recruitment` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `candidates` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `onboarding` | **ALLOW** | REDIR | REDIR | REDIR | REDIR | **ALLOW** | REDIR | REDIR |
| `offboarding` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `assets` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `helpdesk` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `pms` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `projects` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `documents` | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW | ALLOW |
| `reports` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |
| `permissions` | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR | REDIR |

`REDIR` = redirected to `/dashboard/` by Horilla's permission decorator.

## Key Architectural Findings
1. **Self-service views (`employees`, `attendance`, `leave`, `payslips`, `helpdesk`, `projects`, `documents`)** return `200` for all roles and rely on **queryset scoping** (own records / managed team).
2. **`onboarding` correctly distinguished** `HR Manager` and `Recruiter` (`ALLOW`) from the other 6 roles (`REDIR`).
3. **Granular Django Group permissions alone are not always sufficient** for `payroll`, `recruitment`, `asset`, `pms`, and `offboarding` admin list views — Horilla 2.0 also checks specific model-level permissions, `is_superuser`, or `manager`/`recruitment_managers` assignments.
4. **All 8 demo roles were strictly denied `/settings/employee-permission-assign/`**, preserving admin boundary security.
