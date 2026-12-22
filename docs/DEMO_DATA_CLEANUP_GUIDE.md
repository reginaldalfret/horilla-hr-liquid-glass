# Demo Data Cleanup & Re-Seeding Guide

## Regenerating / Re-Running Safely (Idempotent)
```bash
cd /root/projects/horilla-hr
source venv/bin/activate
python manage.py seed_demo_hr --dry-run   # simulate, 0 writes
python manage.py seed_demo_hr             # idempotent upsert
python manage.py seed_demo_hr --verify    # integrity checks
python manage.py seed_demo_hr --report    # counts summary
```

## Safest Full Rollback (Pre-Seed Backup)
To revert strictly to the pre-seed state (preserving `reginaldalfret@gmail.com` and `QA Test Corp`):
```bash
./scripts/stop.sh
su - postgres -c "pg_restore -c -d horilla_db /root/projects/horilla-hr/backups/horilla_db_before_seed_demo_20261222_161113.dump"
./scripts/start.sh
```

## Selective Cleanup Using Manifest
All created primary keys are recorded in `/root/projects/horilla-hr/run/demo_seed_manifest.json` (`chmod 600`). Delete in reverse FK order (Documents/Surveys → Projects/Timesheets → PMS → Helpdesk → Assets → Offboarding → Onboarding → Recruitment → Payroll → Leave → Attendance → Employees/WorkInfo/Users → JobPositions/Departments → Shifts/Types/Holidays → Groups), then remove `media/demo_media/`, `run/demo_seed_manifest.json`, and `run/demo_accounts.json`.
