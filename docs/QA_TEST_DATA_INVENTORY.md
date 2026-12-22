# QA Test Data Inventory & Reversible Cleanup Plan

> **STATUS: NO RECORDS HAVE BEEN DELETED.** All records below are preserved pending explicit user approval.

## Backup Snapshot (Reversible Safety Point)
- **File:** `/root/projects/horilla-hr/backups/horilla_db_qa_snapshot.dump` (`4.7M`, `chmod 600`, PostgreSQL custom format `-Fc`)
- **Local Git Exclude:** Added `run/`, `backups/`, `logs/` to `.git/info/exclude` (never committed).
- **Restore Command (if needed after any future cleanup):**
  ```bash
  su - postgres -c "pg_restore -c -d horilla_db /root/projects/horilla-hr/backups/horilla_db_qa_snapshot.dump"
  ```

## Complete Synthetic QA Record Inventory

| Model | Count | Records (IDs & Key Fields) | Notes |
| --- | --- | --- | --- |
| `base.Company` | 1 | `id=1` — `QA Test Corp` (`hq=True`) | Root tenant company |
| `base.Department` | 2 | `id=1` — `QA Engineering`; `id=2` — `QA Operations Edited` | Linked to `Company(1)` |
| `base.JobPosition` | 2 | `id=1` — `QA Analyst` (`dept=1`); `id=2` — `QA Lead Edited` (`dept=2`) | Child of departments |
| `horilla_auth.HorillaUser` | 2 | `id=1` — `qa.admin@example.test` (superuser); `id=2` — `qa.employee@example.test` (non-admin) | Auth accounts |
| `employee.Employee` | 2 | `id=1` — `QA-0001` `QA Admin`; `id=2` — `QA-0002` `QA Tester Edited` | Linked to users `1`, `2` |
| `employee.EmployeeWorkInformation` | 2 | `id=1` (`emp=1, co=1`); `id=2` (`emp=2, co=1, dept=2, jp=2`) | Org linkage |
| `attendance.Attendance` | 1 | `id=1` (`emp=2`, `2026-12-22`, `08:30`, validated) | Synthetic attendance |
| `leave.LeaveType` | 1 | `id=1` — `QA Annual Leave` (paid, 12 days, `co=1`) | Synthetic leave type |
| `leave.AvailableLeave` | 1 | `id=1` (`emp=2, lt=1`, 12/12 days) | Allocation |
| `leave.LeaveRequest` | 1 | `id=1` (`emp=2, lt=1`, `2026-12-29`, 1 day, `approved`) | Synthetic request |
| `payroll.Contract` | 2 | `id=1` (`emp=1` auto-created); `id=2` (`emp=2` auto-created) | Active default contracts |
| `payroll.Allowance` | 6 | Seeded defaults (`Loan`, `Salary advance`, `Reimbursement`, `Arrears`, `Leave encashment`, `Bonus point encashment`) | **Keep** (system defaults) |
| `payroll.Deduction` | 5 | Seeded defaults (`Loan repayment`, `Salary advance repayment`, `Fine`, `Attendance penalty`, `Recovery`) | **Keep** (system defaults) |
| `recruitment.Recruitment` | 1 | `id=1` — `QA Automation Engineer Opening` (`co=1`, unpublished) | Synthetic opening |
| `recruitment.Stage` | 3 | `id=1` `Applied`; `id=2` `Initial`; `id=3` `QA Screening` (`rec=1`) | Recruitment stages |
| `recruitment.Candidate` | 1 | `id=1` — `QA Candidate` (`qa.candidate@example.test`, `rec=1, stage=3, jp=2`) | Synthetic candidate |

## Foreign-Key Deletion Order (Proposed — Requires Approval)
1. `Candidate(1)` → `Stage(1,2,3)` → `Recruitment(1)`
2. `LeaveRequest(1)` → `AvailableLeave(1)` → `LeaveType(1)`
3. `Attendance(1)`
4. `Contract(1,2)`
5. `EmployeeWorkInformation(1,2)` → `Employee(2)` → `HorillaUser(2)`
6. `JobPosition(1,2)` → `Department(1,2)`
7. **Option A (keep admin login):** Keep `Company(1)`, `Employee(1)`, `HorillaUser(1)` until replaced with your real admin & company.
8. **Option B (full clean reset to first-run wizard):** Delete `Employee(1)`, `HorillaUser(1)`, `Company(1)` — which re-enables `/initialize-database/`.
9. Remove `run/qa_admin.json` and `run/qa_employee.json` after cleanup.
