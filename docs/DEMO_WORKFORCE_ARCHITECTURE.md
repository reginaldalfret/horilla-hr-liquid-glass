# Synthetic Workforce Architecture — Horilla HR `2.0`

## Overview
All synthetic data is attached to the existing active company **`QA Test Corp` (`id=1`)**. Existing administrator `reginaldalfret@gmail.com` (`id=1`) and pre-existing QA records were preserved untouched.

## Organization & Reporting Hierarchy
- **Departments (12 demo, 14 total):** Engineering, Product, Human Resources, Finance, Sales, Marketing, Customer Success, IT Operations, Quality Assurance, Legal & Compliance, Design, Data & Analytics (all prefixed `DEMO - `).
- **Job Positions (20 demo, 22 total):** Linked to valid demo departments.
- **Workforce Tiers (100 demo employees, `DEMO-0101`..`DEMO-0200`):**
  - Indices `0..11`: Department Heads (`reporting_manager_id=None`)
  - Indices `12..23`: Managers (report to Department Heads)
  - Indices `24..39`: Team Leaders (report to Managers)
  - Indices `40..99`: Individual Contributors (report to Team Leaders)
- **Zero self-reporting** verified via `--verify`.
- **Workforce Diversity:** 3 shifts (`General`, `Early`, `Evening`), 3 work types (`On-site`, `Hybrid`, `Remote`), 4 employee types (`Full-time`, `Part-time`, `Probation`, `Contract`), 4 holidays, 5 cities across India.

## Interconnected Module Graph
- **Attendance:** 90-day weekday history (excluding configured holidays) for 45 demo employees — `2,880` rows covering normal shifts, late arrivals, early departures, overtime, and missing check-outs.
- **Leave:** 3 demo leave types (`Annual`, `Sick`, `Casual`), `300` allocations, `60` non-overlapping requests (`approved`, `requested`, `rejected`, `cancelled`) with consistent balances.
- **Payroll:** `100` active INR contracts across 6 salary bands (`₹45,000`–`₹240,000`/month), `30` **draft** payslips (`0` paid, no disbursements).
- **Recruitment & Onboarding:** `20` openings, `80` stages, `100` candidates (valid synthetic PDF resumes in `media/demo_media/`), `15` interviews, `15` onboarding journeys.
- **Offboarding:** `1` ongoing cycle (`DEMO Offboard 2026`), `4` stages, `4` tasks, `8` offboarding employees.
- **Assets:** `7` categories, `1` lot, `80` assets (`50` assigned, `22` available, `8` not available), unique `DEMO-AST-XXXX` tracking IDs.
- **Helpdesk:** `7` ticket types, `60` tickets across priorities/statuses, `60` agent comments.
- **PMS:** `1` review period, `10` objectives, `10` employee objectives, `10` key results, `10` feedbacks.
- **Projects:** `12` projects, `12` stages, `36` tasks (`to_do`, `in_progress`, `completed`, `expired`), `24` timesheets.
- **Documents & Surveys:** `3` document requests, `15` employee documents (valid synthetic PDFs in `media/demo_media/`), `2` surveys.
