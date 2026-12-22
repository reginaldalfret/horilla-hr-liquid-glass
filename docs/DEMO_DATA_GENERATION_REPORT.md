# Demo Data Generation Report — `seed_demo_hr`

## Execution Summary
- **Management Command:** `base/management/commands/seed_demo_hr.py` (new file; zero upstream files modified)
- **Batch ID:** `horilla-demo-v1`
- **Pre-Seed Backup:** `/root/projects/horilla-hr/backups/horilla_db_before_seed_demo_20261222_161113.dump` (`4.7M`, `5,291` TOC entries verified via `pg_restore --list`)
- **Manifest:** `/root/projects/horilla-hr/run/demo_seed_manifest.json` (`chmod 600`, Git-ignored)
- **Role Credentials:** `/root/projects/horilla-hr/run/demo_accounts.json` (`chmod 600`, Git-ignored, never printed)

## Database Totals (Post-Seed `--report`)
| Metric | Count |
| --- | --- |
| Companies | 1 (preserved) |
| Departments / Job Positions | 14 / 22 (12 / 20 demo) |
| Users / Employees | 102 / 102 (100 demo) |
| Attendance Records | 2,881 (2,880 demo) |
| Leave Types / Allocations / Requests | 4 / 301 / 61 |
| Payroll Contracts / Draft Payslips / Paid | 102 / 30 / **0** |
| Recruitments / Candidates / Interviews | 21 / 101 / 15 |
| Onboarding Journeys / Offboarding Cases | 15 / 8 |
| Assets / Assignments | 80 / 50 |
| Helpdesk Tickets / Comments | 60 / 60 |
| PMS Objectives / Employee Objectives / Feedbacks | 10 / 10 / 10 |
| Projects / Tasks / Timesheets | 12 / 36 / 24 |
| Document Requests / Documents | 3 / 15 |
| Surveys | 2 |

## Validation Checks (`seed_demo_hr --verify`)
All **13/13** checks **PASS**: 100+ demo employees, zero self-reporting, single active company, zero demo superusers, existing admin preserved, attendance populated, leave populated, zero paid payslips, draft payslips populated, recruitment & candidates populated, assets populated, helpdesk populated, projects populated.

## Validation Issues Caught & Fixed During `--dry-run`
1. `Candidate.resume` requires a valid PDF (`File must be a PDF.`) → updated generator to emit minimal valid PDF files in `media/demo_media/`.
2. `Offboarding.title` enforces `max_length=20` → shortened to `DEMO Offboard 2026`.
3. `Project` stores member M2M on `Task.task_members`, not `Project.members` → removed `proj.members.add(...)`.
