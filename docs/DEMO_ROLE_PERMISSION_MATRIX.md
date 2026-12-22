# Demo Role & Permission Matrix

All 8 demo role accounts are linked to synthetic employees (`DEMO-0101`..`DEMO-0108`), have **`is_superuser=False`**, **`is_staff=False`**, and store unique random passwords privately in `/root/projects/horilla-hr/run/demo_accounts.json` (`chmod 600`).

| Role | Username | Group | App Scopes | Actions | Admin Perms Denied |
| --- | --- | --- | --- | --- | --- |
| HR Manager | `demo.hr.manager@example.test` | `DEMO Role - HR Manager` | `employee`, `leave`, `attendance`, `onboarding`, `offboarding`, `horilla_documents` | `view`, `add`, `change` | **PASS** |
| Department Manager | `demo.dept.manager@example.test` | `DEMO Role - Department Manager` | `employee`, `attendance`, `leave`, `pms`, `project` | `view`, `change` | **PASS** |
| Team Leader | `demo.team.leader@example.test` | `DEMO Role - Team Leader` | `attendance`, `leave`, `project` | `view`, `change` | **PASS** |
| Employee | `demo.employee@example.test` | `DEMO Role - Employee` | Self-service only | None (default) | **PASS** |
| Payroll Officer | `demo.payroll.officer@example.test` | `DEMO Role - Payroll Officer` | `payroll` | `view`, `add`, `change` | **PASS** |
| Recruiter | `demo.recruiter@example.test` | `DEMO Role - Recruiter` | `recruitment`, `onboarding` | `view`, `add`, `change` | **PASS** |
| Asset Manager | `demo.asset.manager@example.test` | `DEMO Role - Asset Manager` | `asset` | `view`, `add`, `change` | **PASS** |
| Helpdesk Agent | `demo.helpdesk.agent@example.test` | `DEMO Role - Helpdesk Agent` | `helpdesk` | `view`, `add`, `change` | **PASS** |

*Note:* Retrieve demo passwords privately inside Fedora WSL with `python3.12 -c "import json; print(json.load(open('run/demo_accounts.json'))['HR Manager']['password'])"`. Never commit or share `run/demo_accounts.json`.
