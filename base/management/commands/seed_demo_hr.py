"""
Idempotent, manifest-tracked synthetic workforce data generator for Horilla HR 2.0.

Usage:
    python manage.py seed_demo_hr --dry-run
    python manage.py seed_demo_hr
    python manage.py seed_demo_hr --verify
    python manage.py seed_demo_hr --report

Safety invariants:
- Never modifies or deletes existing records (preserves admin & existing company).
- Uses only fictional names, synthetic phone numbers, and @example.test emails.
- Never sends emails, WhatsApp messages, webhooks, or processes real payments.
- Never assigns superuser privileges to demo role accounts.
- Tracks all created primary keys in run/demo_seed_manifest.json (chmod 600).
- Saves generated demo account passwords in run/demo_accounts.json (chmod 600).
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import random
import secrets
import string
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from asset.models import Asset, AssetAssignment, AssetCategory, AssetLot
from attendance.models import Attendance
from base.models import (
    Company,
    Department,
    EmployeeShift,
    EmployeeType,
    Holidays,
    JobPosition,
    WorkType,
)
from employee.models import Employee, EmployeeWorkInformation
from helpdesk.models import Comment, Ticket, TicketType
from horilla_documents.models import Document, DocumentRequest
from leave.models import AvailableLeave, LeaveRequest, LeaveType
from offboarding.models import (
    Offboarding,
    OffboardingEmployee,
    OffboardingStage,
    OffboardingTask,
)
from onboarding.models import CandidateStage, OnboardingStage, OnboardingTask
from payroll.models.models import Contract, Payslip
from pms.models import (
    EmployeeKeyResult,
    EmployeeObjective,
    Feedback,
    KeyResult,
    Objective,
    Period,
    QuestionTemplate,
)
from project.models import Project, ProjectStage, Task, TimeSheet
from recruitment.models import Candidate, InterviewSchedule, Recruitment, Stage
from surveys.models import Survey

BATCH_ID = "horilla-demo-v1"
MANIFEST_PATH = pathlib.Path(settings.BASE_DIR) / "run" / "demo_seed_manifest.json"
ACCOUNTS_PATH = pathlib.Path(settings.BASE_DIR) / "run" / "demo_accounts.json"
DEMO_MEDIA_DIR = pathlib.Path(settings.MEDIA_ROOT) / "demo_media"

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Ananya", "Diya", "Saanvi", "Aadhya", "Kavya", "Meera",
    "Riya", "Nisha", "Priya", "Sneha", "Rohan", "Karan", "Vikram", "Nikhil",
    "Siddharth", "Manish", "Deepak", "Suresh", "Rahul", "Amit", "Neha", "Pooja",
    "Divya", "Shruti", "Swati", "Tanvi", "Varun", "Harsh", "Pranav", "Gaurav",
]
LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Reddy", "Nair", "Iyer", "Menon", "Kulkarni",
    "Desai", "Joshi", "Rao", "Pillai", "Gupta", "Mehta", "Malhotra", "Kapoor",
    "Chopra", "Bhat", "Shetty", "Chatterjee", "Banerjee", "Das", "Bose", "Sen",
    "Jain", "Agarwal", "Mishra", "Pandey", "Tiwari", "Sinha", "Thakur", "Chauhan",
]

DEMO_DEPARTMENTS = [
    "DEMO - Engineering",
    "DEMO - Product",
    "DEMO - Human Resources",
    "DEMO - Finance",
    "DEMO - Sales",
    "DEMO - Marketing",
    "DEMO - Customer Success",
    "DEMO - IT Operations",
    "DEMO - Quality Assurance",
    "DEMO - Legal & Compliance",
    "DEMO - Design",
    "DEMO - Data & Analytics",
]

DEMO_POSITIONS = [
    ("Software Engineer", "DEMO - Engineering"),
    ("Senior Software Engineer", "DEMO - Engineering"),
    ("Engineering Manager", "DEMO - Engineering"),
    ("Product Manager", "DEMO - Product"),
    ("Associate Product Manager", "DEMO - Product"),
    ("HR Manager", "DEMO - Human Resources"),
    ("HR Executive", "DEMO - Human Resources"),
    ("Payroll Officer", "DEMO - Finance"),
    ("Financial Analyst", "DEMO - Finance"),
    ("Account Executive", "DEMO - Sales"),
    ("Sales Manager", "DEMO - Sales"),
    ("Marketing Specialist", "DEMO - Marketing"),
    ("Customer Success Lead", "DEMO - Customer Success"),
    ("IT Systems Admin", "DEMO - IT Operations"),
    ("Asset Manager", "DEMO - IT Operations"),
    ("Helpdesk Agent", "DEMO - IT Operations"),
    ("QA Engineer", "DEMO - Quality Assurance"),
    ("Compliance Specialist", "DEMO - Legal & Compliance"),
    ("UX Designer", "DEMO - Design"),
    ("Data Analyst", "DEMO - Data & Analytics"),
]

ROLE_SPECS = [
    {
        "role": "HR Manager",
        "username": "demo.hr.manager@example.test",
        "emp_index": 0,
        "group_name": "DEMO Role - HR Manager",
        "app_labels": ["employee", "leave", "attendance", "onboarding", "offboarding", "horilla_documents"],
        "actions": ["view", "add", "change"],
    },
    {
        "role": "Department Manager",
        "username": "demo.dept.manager@example.test",
        "emp_index": 1,
        "group_name": "DEMO Role - Department Manager",
        "app_labels": ["employee", "attendance", "leave", "pms", "project"],
        "actions": ["view", "change"],
    },
    {
        "role": "Team Leader",
        "username": "demo.team.leader@example.test",
        "emp_index": 2,
        "group_name": "DEMO Role - Team Leader",
        "app_labels": ["attendance", "leave", "project"],
        "actions": ["view", "change"],
    },
    {
        "role": "Employee",
        "username": "demo.employee@example.test",
        "emp_index": 3,
        "group_name": "DEMO Role - Employee",
        "app_labels": [],
        "actions": [],
    },
    {
        "role": "Payroll Officer",
        "username": "demo.payroll.officer@example.test",
        "emp_index": 4,
        "group_name": "DEMO Role - Payroll Officer",
        "app_labels": ["payroll"],
        "actions": ["view", "add", "change"],
    },
    {
        "role": "Recruiter",
        "username": "demo.recruiter@example.test",
        "emp_index": 5,
        "group_name": "DEMO Role - Recruiter",
        "app_labels": ["recruitment", "onboarding"],
        "actions": ["view", "add", "change"],
    },
    {
        "role": "Asset Manager",
        "username": "demo.asset.manager@example.test",
        "emp_index": 6,
        "group_name": "DEMO Role - Asset Manager",
        "app_labels": ["asset"],
        "actions": ["view", "add", "change"],
    },
    {
        "role": "Helpdesk Agent",
        "username": "demo.helpdesk.agent@example.test",
        "emp_index": 7,
        "group_name": "DEMO Role - Helpdesk Agent",
        "app_labels": ["helpdesk"],
        "actions": ["view", "add", "change"],
    },
]


class Command(BaseCommand):
    help = "Seed an idempotent, manifest-tracked synthetic workforce dataset for Horilla HR."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Plan and simulate without persisting changes.")
        parser.add_argument("--verify", action="store_true", help="Verify integrity of the seeded demo dataset.")
        parser.add_argument("--report", action="store_true", help="Print summary counts from the database & manifest.")

    def handle(self, *args, **options):
        if options["verify"]:
            return self._verify()
        if options["report"]:
            return self._report()
        return self._seed(dry_run=options["dry_run"])

    def _safe_write_json(self, path: pathlib.Path, data: dict):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        os.chmod(path, 0o600)

    def _ensure_sample_pdf(self, filename: str, title: str) -> str:
        DEMO_MEDIA_DIR.mkdir(parents=True, exist_ok=True)
        fpath = DEMO_MEDIA_DIR / filename
        if not fpath.exists():
            safe = title.replace("(", "").replace(")", "")
            pdf = (
                f"%PDF-1.4\n"
                f"1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n"
                f"2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n"
                f"3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj\n"
                f"4 0 obj<< /Length {len(safe) + 44} >>stream\nBT /F1 14 Tf 72 720 Td ({safe}) Tj ET\nendstream\nendobj\n"
                f"5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n"
                f"xref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000241 00000 n \n0000000340 00000 n \n"
                f"trailer<< /Size 6 /Root 1 0 R >>\nstartxref\n410\n%%EOF\n"
            ).encode("latin-1")
            fpath.write_bytes(pdf)
        return f"demo_media/{filename}"

    def _seed(self, dry_run: bool):
        rng = random.Random(20261222)
        today = datetime.date.today()
        company = Company.objects.first()
        if not company:
            raise RuntimeError("No Company exists. Complete Horilla initialization first.")

        User = get_user_model()
        manifest: dict = {
            "batch_id": BATCH_ID,
            "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "company_id": company.id,
            "company_name": company.company,
            "models": {},
        }

        def track(label: str, pk: int):
            manifest["models"].setdefault(label, [])
            if pk not in manifest["models"][label]:
                manifest["models"][label].append(pk)

        self.stdout.write(f"Seeding synthetic workforce for company='{company.company}' (id={company.id}), dry_run={dry_run}...")

        with transaction.atomic():
            # 1. Reference Data: Shifts, Work Types, Employee Types, Holidays
            shifts = []
            for sname in ["General Shift (DEMO)", "Early Shift (DEMO)", "Evening Shift (DEMO)"]:
                obj, _ = EmployeeShift.objects.get_or_create(employee_shift=sname)
                shifts.append(obj)
                track("base.EmployeeShift", obj.id)

            work_types = []
            for wname in ["On-site (DEMO)", "Hybrid (DEMO)", "Remote (DEMO)"]:
                obj, _ = WorkType.objects.get_or_create(work_type=wname)
                work_types.append(obj)
                track("base.WorkType", obj.id)

            emp_types = []
            for ename in ["Full-time (DEMO)", "Part-time (DEMO)", "Probation (DEMO)", "Contract (DEMO)"]:
                obj, _ = EmployeeType.objects.get_or_create(employee_type=ename)
                emp_types.append(obj)
                track("base.EmployeeType", obj.id)

            holidays = [
                ("DEMO New Year", datetime.date(today.year, 1, 1)),
                ("DEMO Republic Day", datetime.date(today.year, 1, 26)),
                ("DEMO Independence Day", datetime.date(today.year, 8, 15)),
                ("DEMO Year End Holiday", datetime.date(today.year, 12, 25)),
            ]
            holiday_dates = set()
            for hname, hdate in holidays:
                h, _ = Holidays.objects.get_or_create(name=hname, start_date=hdate, defaults={"end_date": hdate, "recurring": False})
                holiday_dates.add(hdate)
                track("base.Holidays", h.id)

            # 2. Departments (12) & Job Positions (20)
            dept_map = {}
            for dname in DEMO_DEPARTMENTS:
                d, _ = Department.objects.get_or_create(department=dname)
                d.company_id.add(company)
                dept_map[dname] = d
                track("base.Department", d.id)

            pos_list = []
            for pname, dname in DEMO_POSITIONS:
                jp, _ = JobPosition.objects.get_or_create(job_position=pname, department_id=dept_map[dname])
                pos_list.append(jp)
                track("base.JobPosition", jp.id)

            # 3. 100 Synthetic Employees with deterministic emails/badges & valid hierarchy
            demo_emps: list[Employee] = []
            for idx in range(100):
                badge = f"DEMO-{101 + idx:04d}"
                fname = FIRST_NAMES[idx % len(FIRST_NAMES)]
                lname = LAST_NAMES[(idx * 7 + idx // len(FIRST_NAMES)) % len(LAST_NAMES)]
                email = f"demo.emp{101 + idx:04d}@example.test"
                phone = f"90000{101 + idx:05d}"
                gender = ["male", "female", "other"][idx % 3] if idx % 17 else "other"

                user, _ = User.objects.get_or_create(
                    username=email,
                    defaults={
                        "email": email,
                        "is_superuser": False,
                        "is_staff": False,
                        "is_active": True,
                    },
                )
                if not user.has_usable_password():
                    user.set_unusable_password()
                    user.save(update_fields=["password"])
                track("horilla_auth.HorillaUser", user.id)

                emp, _ = Employee.objects.get_or_create(
                    employee_user_id=user,
                    defaults={
                        "badge_id": badge,
                        "employee_first_name": fname,
                        "employee_last_name": lname,
                        "email": email,
                        "phone": phone,
                        "gender": gender,
                        "is_active": True,
                        "address": f"{10 + idx} Demo Tech Park",
                        "city": ["Bengaluru", "Hyderabad", "Pune", "Chennai", "Mumbai"][idx % 5],
                        "country": "India",
                    },
                )
                demo_emps.append(emp)
                track("employee.Employee", emp.id)

            # Assign departments, positions, hierarchy (0..11 dept heads, 12..23 managers, 24..39 leads, 40..99 ICs)
            for idx, emp in enumerate(demo_emps):
                jp = pos_list[idx % len(pos_list)]
                dept = jp.department_id
                if idx < 12:
                    mgr = None
                elif idx < 24:
                    mgr = demo_emps[idx % 12]
                elif idx < 40:
                    mgr = demo_emps[12 + (idx % 12)]
                else:
                    mgr = demo_emps[24 + (idx % 16)]
                if mgr and mgr.id == emp.id:
                    mgr = None

                join_date = today - datetime.timedelta(days=rng.randint(30, 1200))
                wi, _ = EmployeeWorkInformation.objects.get_or_create(employee_id=emp)
                wi.company_id = company
                wi.department_id = dept
                wi.job_position_id = jp
                wi.reporting_manager_id = mgr
                wi.shift_id = shifts[idx % len(shifts)]
                wi.work_type_id = work_types[idx % len(work_types)]
                wi.employee_type_id = emp_types[idx % len(emp_types)]
                wi.date_joining = join_date
                wi.location = ["Bengaluru HQ", "Hyderabad Hub", "Pune Office", "Remote"][idx % 4]
                wi.save()
                track("employee.EmployeeWorkInformation", wi.id)

            # 4. 8 Role-Based Test Accounts (NO superusers, unique strong passwords stored in run/demo_accounts.json)
            existing_creds = {}
            if ACCOUNTS_PATH.exists() and not dry_run:
                try:
                    existing_creds = json.loads(ACCOUNTS_PATH.read_text(encoding="utf-8"))
                except Exception:
                    existing_creds = {}

            role_creds = {}
            alphabet = string.ascii_letters + string.digits + "!@#$%&*"
            for spec in ROLE_SPECS:
                emp = demo_emps[spec["emp_index"]]
                u = emp.employee_user_id
                if u.username != spec["username"]:
                    if not User.objects.filter(username=spec["username"]).exclude(pk=u.pk).exists():
                        u.username = spec["username"]
                        u.email = spec["username"]
                        emp.email = spec["username"]
                        emp.save(update_fields=["email"])
                pw = existing_creds.get(spec["role"], {}).get("password") or (
                    "Dm!" + "".join(secrets.choice(alphabet) for _ in range(18))
                )
                u.set_password(pw)
                u.is_superuser = False
                u.is_staff = False
                u.is_active = True
                u.save()

                grp, _ = Group.objects.get_or_create(name=spec["group_name"])
                if spec["app_labels"]:
                    perms = Permission.objects.filter(content_type__app_label__in=spec["app_labels"])
                    matched = [p for p in perms if any(p.codename.startswith(f"{act}_") for act in spec["actions"])]
                    grp.permissions.set(matched)
                u.groups.add(grp)
                track("auth.Group", grp.id)

                role_creds[spec["role"]] = {
                    "username": u.username,
                    "email": u.email,
                    "password": pw,
                    "employee_badge": emp.badge_id,
                    "group": spec["group_name"],
                }

            # 5. Leave Types (3), Allocations (300), Non-overlapping Leave Requests (~120)
            leave_types = []
            for lname, payment, days in [
                ("Annual Leave (DEMO)", "paid", 18),
                ("Sick Leave (DEMO)", "paid", 10),
                ("Casual Leave (DEMO)", "paid", 6),
            ]:
                lt, _ = LeaveType.objects.get_or_create(
                    name=lname,
                    defaults={
                        "payment": payment,
                        "count": days,
                        "period_in": "day",
                        "total_days": days,
                        "require_approval": "yes",
                        "company_id": company,
                    },
                )
                leave_types.append(lt)
                track("leave.LeaveType", lt.id)

            for emp in demo_emps:
                for lt in leave_types:
                    al, _ = AvailableLeave.objects.get_or_create(
                        employee_id=emp,
                        leave_type_id=lt,
                        defaults={"available_days": lt.total_days, "carryforward_days": 0, "total_leave_days": lt.total_days},
                    )
                    track("leave.AvailableLeave", al.id)

            statuses = ["approved", "approved", "requested", "rejected", "cancelled"]
            for idx in range(60):
                emp = demo_emps[idx % len(demo_emps)]
                lt = leave_types[idx % len(leave_types)]
                offset = -60 + (idx % 10) * 8 + (idx // 10)
                start_d = today + datetime.timedelta(days=offset)
                if start_d.weekday() >= 5:
                    start_d += datetime.timedelta(days=(7 - start_d.weekday()))
                if not LeaveRequest.objects.filter(employee_id=emp, start_date=start_d).exists():
                    st = statuses[idx % len(statuses)]
                    lr = LeaveRequest.objects.create(
                        employee_id=emp,
                        leave_type_id=lt,
                        start_date=start_d,
                        end_date=start_d,
                        requested_days=1,
                        description=f"DEMO {st} leave request #{idx + 1}",
                        status=st,
                    )
                    if st == "approved":
                        al = AvailableLeave.objects.filter(employee_id=emp, leave_type_id=lt).first()
                        if al and al.available_days >= 1:
                            al.available_days = max(0, al.available_days - 1)
                            al.save(update_fields=["available_days"])
                    track("leave.LeaveRequest", lr.id)

            # 6. Attendance (90-day window across first 45 demo employees, respecting weekends & holidays)
            att_created = 0
            existing_att_keys = set(
                Attendance.objects.filter(employee_id__in=demo_emps).values_list("employee_id_id", "attendance_date")
            )
            att_batch = []
            for d_off in range(1, 91):
                day = today - datetime.timedelta(days=d_off)
                if day.weekday() >= 5 or day in holiday_dates:
                    continue
                for emp_i in range(45):
                    emp = demo_emps[emp_i]
                    if (emp.id, day) in existing_att_keys:
                        continue
                    mode = (d_off + emp_i) % 20
                    if mode == 0:
                        # Missing check-out
                        in_t, out_t, out_d, wh, val = datetime.time(9, 10), None, None, "00:00", False
                    elif mode in (1, 2):
                        # Late arrival
                        in_t, out_t, out_d, wh, val = datetime.time(10, 15), datetime.time(18, 0), day, "07:45", True
                    elif mode == 3:
                        # Overtime
                        in_t, out_t, out_d, wh, val = datetime.time(9, 0), datetime.time(19, 30), day, "10:30", True
                    elif mode == 4:
                        # Early departure
                        in_t, out_t, out_d, wh, val = datetime.time(9, 0), datetime.time(16, 30), day, "07:30", True
                    else:
                        in_t, out_t, out_d, wh, val = datetime.time(9, 0), datetime.time(17, 30), day, "08:30", True

                    att_batch.append(
                        Attendance(
                            employee_id=emp,
                            attendance_date=day,
                            attendance_clock_in_date=day,
                            attendance_clock_in=in_t,
                            attendance_clock_out_date=out_d,
                            attendance_clock_out=out_t,
                            attendance_worked_hour=wh,
                            minimum_hour="08:00",
                            attendance_validated=val,
                            shift_id=shifts[emp_i % len(shifts)],
                            work_type_id=work_types[emp_i % len(work_types)],
                        )
                    )
            if att_batch:
                Attendance.objects.bulk_create(att_batch, batch_size=500, ignore_conflicts=True)
                att_created = len(att_batch)

            # 7. Payroll Contracts (INR bands) & DRAFT Payslips (NEVER paid!)
            salary_bands = [45000, 65000, 90000, 125000, 180000, 240000]
            for idx, emp in enumerate(demo_emps):
                wage = salary_bands[idx % len(salary_bands)]
                c = Contract.objects.filter(employee_id=emp).order_by("-id").first()
                if c:
                    if not c.contract_name.endswith("(DEMO)"):
                        c.contract_name = f"{emp.employee_first_name} {emp.badge_id} (DEMO)"
                    c.wage = wage
                    c.wage_type = "monthly"
                    c.pay_frequency = "monthly"
                    c.contract_status = "active"
                    c.save()
                else:
                    c = Contract.objects.create(
                        contract_name=f"{emp.employee_first_name} {emp.badge_id} (DEMO)",
                        employee_id=emp,
                        contract_start_date=today - datetime.timedelta(days=180),
                        wage=wage,
                        wage_type="monthly",
                        pay_frequency="monthly",
                        contract_status="active",
                    )
                track("payroll.Contract", c.id)

            # Draft payslips for previous month for 30 demo employees
            prev_end = today.replace(day=1) - datetime.timedelta(days=1)
            prev_start = prev_end.replace(day=1)
            for idx in range(30):
                emp = demo_emps[idx]
                basic = salary_bands[idx % len(salary_bands)]
                ps, _ = Payslip.objects.get_or_create(
                    employee_id=emp,
                    start_date=prev_start,
                    end_date=prev_end,
                    defaults={
                        "basic_pay": basic,
                        "gross_pay": round(basic * 1.2, 2),
                        "deduction": round(basic * 0.1, 2),
                        "net_pay": round(basic * 1.1, 2),
                        "status": "draft",
                        "pay_head_data": {
                            "allowances": [{"title": "HRA (DEMO)", "amount": round(basic * 0.2, 2)}],
                            "deductions": [{"title": "PF (DEMO)", "amount": round(basic * 0.1, 2)}],
                            "demo": True,
                        },
                        "sent_to_employee": False,
                    },
                )
                track("payroll.Payslip", ps.id)

            # 8. Recruitment (20 openings, 100 candidates, stages, interviews)
            dummy_resume = self._ensure_sample_pdf("demo_resume.pdf", "Synthetic DEMO candidate resume - not real personal data")
            recruitments = []
            for idx in range(20):
                jp = pos_list[idx % len(pos_list)]
                rec, _ = Recruitment.objects.get_or_create(
                    title=f"DEMO Opening {idx + 1:02d} — {jp.job_position}",
                    defaults={
                        "company_id": company,
                        "vacancy": 1 + (idx % 3),
                        "start_date": today - datetime.timedelta(days=30),
                        "end_date": today + datetime.timedelta(days=45),
                        "description": f"Synthetic DEMO recruitment opening for {jp.job_position}.",
                        "is_published": False,
                        "closed": idx >= 17,
                    },
                )
                rec.open_positions.add(jp)
                rec.recruitment_managers.add(demo_emps[5])
                recruitments.append(rec)
                track("recruitment.Recruitment", rec.id)

            rec_stages = {}
            for rec in recruitments:
                stgs = []
                for sname, stype in [("Applied", "applied"), ("Screening", "initial"), ("Interview", "interview"), ("Shortlisted", "shortlisted")]:
                    st, _ = Stage.objects.get_or_create(recruitment_id=rec, stage=sname, defaults={"stage_type": stype})
                    stgs.append(st)
                    track("recruitment.Stage", st.id)
                rec_stages[rec.id] = stgs

            candidates = []
            for idx in range(100):
                rec = recruitments[idx % len(recruitments)]
                jp = rec.open_positions.first() or pos_list[idx % len(pos_list)]
                stgs = rec_stages[rec.id]
                c_email = f"demo.candidate{idx + 1:03d}@example.test"
                cand, _ = Candidate.objects.get_or_create(
                    email=c_email,
                    recruitment_id=rec,
                    defaults={
                        "name": f"Demo Candidate {idx + 1:03d}",
                        "mobile": f"91111{idx + 1:05d}",
                        "stage_id": stgs[idx % len(stgs)],
                        "job_position_id": jp,
                        "hired": idx < 15,
                        "canceled": 85 <= idx < 95,
                        "resume": dummy_resume,
                    },
                )
                candidates.append(cand)
                track("recruitment.Candidate", cand.id)

            for idx in range(15):
                cand = candidates[idx]
                if not InterviewSchedule.objects.filter(candidate_id=cand).exists():
                    iv = InterviewSchedule.objects.create(
                        candidate_id=cand,
                        interview_date=today + datetime.timedelta(days=idx % 10),
                        interview_time=datetime.time(11, 0),
                        description="DEMO interview schedule (no notification sent).",
                        completed=idx < 8,
                    )
                    iv.employee_id.add(demo_emps[5])
                    track("recruitment.InterviewSchedule", iv.id)

            # 9. Onboarding (15 journeys)
            ob_stages = []
            for st_title, st_seq in [("Offer Accepted (DEMO)", 1), ("Document Check (DEMO)", 2), ("IT Setup (DEMO)", 3), ("Orientation (DEMO)", 4)]:
                osg, _ = OnboardingStage.objects.get_or_create(
                    stage_title=st_title,
                    recruitment_id=recruitments[0],
                    defaults={"sequence": st_seq},
                )
                ob_stages.append(osg)
                track("onboarding.OnboardingStage", osg.id)
                ot, _ = OnboardingTask.objects.get_or_create(task_title=f"Complete {st_title}", stage_id=osg)
                ot.employee_id.add(demo_emps[0])
                track("onboarding.OnboardingTask", ot.id)

            for idx in range(15):
                cand = candidates[idx]
                cs, _ = CandidateStage.objects.get_or_create(
                    candidate_id=cand,
                    defaults={"onboarding_stage_id": ob_stages[idx % len(ob_stages)], "sequence": idx},
                )
                track("onboarding.CandidateStage", cs.id)

            # 10. Offboarding (8 cases)
            offb, _ = Offboarding.objects.get_or_create(
                title="DEMO Offboard 2026",
                defaults={"description": "Synthetic offboarding cases for workflow QA.", "status": "ongoing", "company_id": company},
            )
            track("offboarding.Offboarding", offb.id)
            offb_stages = []
            for ot_title, ot_type in [("Notice Period", "notice_period"), ("Asset Handover", "handover"), ("Exit Interview", "interview"), ("FnF Review", "fnf")]:
                osg, _ = OffboardingStage.objects.get_or_create(title=ot_title, offboarding_id=offb, defaults={"type": ot_type})
                offb_stages.append(osg)
                track("offboarding.OffboardingStage", osg.id)
                tk, _ = OffboardingTask.objects.get_or_create(title=f"{ot_title} (D)", stage_id=osg)
                track("offboarding.OffboardingTask", tk.id)

            for idx in range(8):
                emp = demo_emps[92 + idx]
                oe, _ = OffboardingEmployee.objects.get_or_create(
                    employee_id=emp,
                    defaults={
                        "stage_id": offb_stages[idx % len(offb_stages)],
                        "notice_period_starts": today - datetime.timedelta(days=15),
                        "notice_period_ends": today + datetime.timedelta(days=15),
                        "notice_period": 30,
                        "unit": "day",
                    },
                )
                track("offboarding.OffboardingEmployee", oe.id)

            # 11. Asset Management (80 fictional assets)
            cat_names = ["Laptop", "Desktop", "Monitor", "Keyboard", "Mobile", "Office Equipment", "Accessories"]
            cats = []
            for cn in cat_names:
                c_obj, _ = AssetCategory.objects.get_or_create(
                    asset_category_name=f"{cn} (DEMO)",
                    defaults={"asset_category_description": f"Synthetic DEMO {cn} category"},
                )
                cats.append(c_obj)
                track("asset.AssetCategory", c_obj.id)
            lot, _ = AssetLot.objects.get_or_create(lot_number="DEMO-LOT-2026-01", defaults={"lot_description": "Synthetic DEMO asset lot"})
            track("asset.AssetLot", lot.id)

            for idx in range(80):
                cat = cats[idx % len(cats)]
                st = "In use" if idx < 50 else ("Available" if idx < 72 else "Not-Available")
                tr_id = f"DEMO-AST-{idx + 1:04d}"
                asset, _ = Asset.objects.get_or_create(
                    asset_tracking_id=tr_id,
                    defaults={
                        "asset_name": f"{cat.asset_category_name.replace(' (DEMO)', '')} #{idx + 1:03d}",
                        "asset_purchase_date": today - datetime.timedelta(days=rng.randint(60, 700)),
                        "asset_purchase_cost": Decimal(str(rng.randint(2500, 120000))),
                        "asset_category_id": cat,
                        "asset_lot_number_id": lot,
                        "asset_status": st,
                        "asset_description": "Synthetic DEMO asset — not real inventory.",
                    },
                )
                track("asset.Asset", asset.id)
                if st == "In use":
                    emp = demo_emps[idx % len(demo_emps)]
                    if not AssetAssignment.objects.filter(asset_id=asset).exists():
                        aa = AssetAssignment.objects.create(
                            asset_id=asset,
                            assigned_to_employee_id=emp,
                            assigned_by_employee_id=demo_emps[6],
                            assigned_date=today - datetime.timedelta(days=rng.randint(10, 180)),
                        )
                        track("asset.AssetAssignment", aa.id)

            # 12. Helpdesk (60 tickets + comments)
            ttypes = []
            for tname, tcode, pfx in [
                ("Login Problem (DEMO)", "service_request", "LOG"),
                ("Hardware Request (DEMO)", "service_request", "HRD"),
                ("Software Access (DEMO)", "service_request", "SFT"),
                ("Payroll Question (DEMO)", "complaint", "PAY"),
                ("Attendance Correction (DEMO)", "service_request", "ATT"),
                ("Leave Question (DEMO)", "suggestion", "LVE"),
                ("Document Request (DEMO)", "service_request", "DOC"),
            ]:
                tt, _ = TicketType.objects.get_or_create(title=tname, defaults={"type": tcode, "prefix": pfx})
                ttypes.append(tt)
                track("helpdesk.TicketType", tt.id)

            t_statuses = ["new", "in_progress", "on_hold", "resolved", "canceled"]
            t_priorities = ["low", "medium", "high"]
            existing_ticket_titles = set(Ticket.objects.values_list("title", flat=True))
            for idx in range(60):
                title = f"DEMO Ticket #{idx + 1:03d} — {ttypes[idx % len(ttypes)].title}"
                if title in existing_ticket_titles:
                    continue
                tk = Ticket.objects.create(
                    title=title,
                    employee_id=demo_emps[idx % len(demo_emps)],
                    ticket_type=ttypes[idx % len(ttypes)],
                    description="Synthetic DEMO helpdesk ticket for QA testing.",
                    priority=t_priorities[idx % 3],
                    status=t_statuses[idx % len(t_statuses)],
                    assigning_type="department",
                    raised_on=str(dept_map[DEMO_DEPARTMENTS[idx % len(DEMO_DEPARTMENTS)]].id),
                )
                tk.assigned_to.add(demo_emps[7])
                track("helpdesk.Ticket", tk.id)
                cm = Comment.objects.create(ticket=tk, employee_id=demo_emps[7], comment="DEMO agent acknowledgement comment.")
                track("helpdesk.Comment", cm.id)

            # 13. Performance Management (PMS)
            period, _ = Period.objects.get_or_create(
                period_name="DEMO Q4 2026 Review",
                defaults={"start_date": today - datetime.timedelta(days=60), "end_date": today + datetime.timedelta(days=30)},
            )
            track("pms.Period", period.id)
            kr_tpl, _ = KeyResult.objects.get_or_create(
                title="DEMO Delivery Velocity",
                defaults={"description": "Synthetic KR metric", "progress_type": "%", "target_value": 100},
            )
            track("pms.KeyResult", kr_tpl.id)
            q_tpl, _ = QuestionTemplate.objects.get_or_create(question_template="DEMO Quarterly Review Template")
            track("pms.QuestionTemplate", q_tpl.id)

            pms_statuses = ["On Track", "Behind", "At Risk", "Closed", "Not Started"]
            for idx in range(10):
                obj, _ = Objective.objects.get_or_create(
                    title=f"DEMO Objective {idx + 1:02d}",
                    defaults={"description": "Synthetic performance objective.", "duration": 90, "duration_unit": "days"},
                )
                track("pms.Objective", obj.id)
                emp = demo_emps[idx]
                eobj, _ = EmployeeObjective.objects.get_or_create(
                    employee_id=emp,
                    objective_id=obj,
                    defaults={
                        "start_date": today - datetime.timedelta(days=45),
                        "end_date": today + datetime.timedelta(days=45),
                        "status": pms_statuses[idx % len(pms_statuses)],
                    },
                )
                track("pms.EmployeeObjective", eobj.id)
                ekr, _ = EmployeeKeyResult.objects.get_or_create(
                    employee_objective_id=eobj,
                    key_result_id=kr_tpl,
                    defaults={"progress_type": "%", "target_value": 100, "current_value": rng.randint(25, 100), "status": pms_statuses[idx % len(pms_statuses)]},
                )
                track("pms.EmployeeKeyResult", ekr.id)
                fb, _ = Feedback.objects.get_or_create(
                    review_cycle=f"DEMO Cycle {idx + 1:02d}",
                    employee_id=emp,
                    question_template_id=q_tpl,
                    defaults={"manager_id": demo_emps[1], "start_date": today - datetime.timedelta(days=15), "end_date": today + datetime.timedelta(days=15), "status": pms_statuses[idx % len(pms_statuses)]},
                )
                track("pms.Feedback", fb.id)

            # 14. Projects (12), Stages, Tasks (36), Timesheets (24)
            t_st = ["to_do", "in_progress", "completed", "expired"]
            for idx in range(12):
                proj, _ = Project.objects.get_or_create(
                    title=f"DEMO Project {idx + 1:02d}",
                    defaults={
                        "start_date": today - datetime.timedelta(days=45),
                        "end_date": today + datetime.timedelta(days=60),
                        "description": "Synthetic DEMO project for QA.",
                        "status": "in_progress" if idx < 9 else "completed",
                    },
                )
                proj.managers.add(demo_emps[idx % 12])
                track("project.Project", proj.id)
                psg, _ = ProjectStage.objects.get_or_create(title=f"Execution (DEMO)", project=proj)
                track("project.ProjectStage", psg.id)
                for j in range(3):
                    tsk, _ = Task.objects.get_or_create(
                        title=f"DEMO P{idx + 1:02d} Task {j + 1}",
                        project=proj,
                        defaults={"stage": psg, "description": "Synthetic project task.", "status": t_st[(idx + j) % 4]},
                    )
                    tsk.task_managers.add(demo_emps[idx % 12])
                    tsk.task_members.add(demo_emps[40 + (idx % 20)])
                    track("project.Task", tsk.id)
                    if j < 2:
                        ts, _ = TimeSheet.objects.get_or_create(
                            employee_id=demo_emps[40 + (idx % 20)],
                            project_id=proj,
                            task_id=tsk,
                            defaults={"date": today - datetime.timedelta(days=j + 1), "time_spent": "02:30", "status": "completed"},
                        )
                        track("project.TimeSheet", ts.id)

            # 15. Document Management (synthetic files under media/demo_media/)
            dummy_doc = self._ensure_sample_pdf("demo_document.pdf", "Synthetic DEMO employee document - not real identity data")
            for idx, req_title in enumerate(["Address Proof (DEMO)", "Degree Certificate (DEMO)", "Signed Handbook (DEMO)"]):
                dr, _ = DocumentRequest.objects.get_or_create(title=req_title, defaults={"format": "pdf", "max_size": 5})
                track("horilla_documents.DocumentRequest", dr.id)
                for e_i in range(5):
                    doc_title = f"{req_title} — {demo_emps[e_i].badge_id}"
                    doc, _ = Document.objects.get_or_create(
                        title=doc_title,
                        employee_id=demo_emps[e_i],
                        defaults={
                            "document_request_id": dr,
                            "document": dummy_doc,
                            "status": ["requested", "approved", "rejected"][(idx + e_i) % 3],
                        },
                    )
                    track("horilla_documents.Document", doc.id)

            # 16. Surveys (2)
            for idx, stitle in enumerate(["DEMO Employee Pulse Survey", "DEMO Onboarding Feedback Survey"]):
                sv, _ = Survey.objects.get_or_create(
                    title=stitle,
                    defaults={"status": "draft" if idx == 0 else "open", "audience": "all", "description": "Synthetic DEMO survey."},
                )
                track("surveys.Survey", sv.id)

            manifest["attendance_created_this_run"] = att_created
            manifest["summary_counts"] = {k: len(v) for k, v in manifest["models"].items()}

            if dry_run:
                transaction.set_rollback(True)
                self.stdout.write(self.style.WARNING("DRY RUN complete — transaction rolled back, 0 rows written."))
                self.stdout.write(json.dumps(manifest["summary_counts"], indent=2))
                return

        self._safe_write_json(MANIFEST_PATH, manifest)
        self._safe_write_json(ACCOUNTS_PATH, role_creds)
        self.stdout.write(self.style.SUCCESS(f"Seed complete! Manifest saved to {MANIFEST_PATH} (chmod 600)."))
        self.stdout.write(self.style.SUCCESS(f"Demo role accounts saved to {ACCOUNTS_PATH} (chmod 600, passwords not printed)."))
        self.stdout.write(json.dumps(manifest["summary_counts"], indent=2))
        self.stdout.write(f"Attendance rows inserted this run: {att_created}")

    def _verify(self):
        checks = []
        def chk(name, ok, detail=""):
            checks.append((name, ok, detail))
            status = "PASS" if ok else "FAIL"
            self.stdout.write(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

        company = Company.objects.first()
        demo_emps = Employee.objects.filter(badge_id__startswith="DEMO-")
        chk("100+ demo employees exist", demo_emps.count() >= 100, f"count={demo_emps.count()}")

        self_reports = EmployeeWorkInformation.objects.filter(employee_id=models_f("reporting_manager_id")).count()
        chk("No employee reports to self", self_reports == 0, f"self_reports={self_reports}")

        wrong_co = EmployeeWorkInformation.objects.filter(employee_id__in=demo_emps).exclude(company_id=company).count()
        chk("All demo employees belong to active company", wrong_co == 0, f"wrong_company={wrong_co}")

        User = get_user_model()
        demo_supers = User.objects.filter(email__startswith="demo.", is_superuser=True).count()
        chk("Zero demo accounts have superuser", demo_supers == 0, f"demo_supers={demo_supers}")

        admin_ok = User.objects.filter(username="reginaldalfret@gmail.com", is_superuser=True).exists()
        chk("Existing admin preserved", admin_ok)

        att_cnt = Attendance.objects.filter(employee_id__in=demo_emps).count()
        chk("Attendance history populated", att_cnt > 1000, f"count={att_cnt}")

        lv_cnt = LeaveRequest.objects.filter(employee_id__in=demo_emps).count()
        chk("Leave requests populated", lv_cnt >= 50, f"count={lv_cnt}")

        ps_paid = Payslip.objects.filter(status="paid").count()
        chk("Zero payslips marked paid", ps_paid == 0, f"paid={ps_paid}")

        ps_cnt = Payslip.objects.filter(employee_id__in=demo_emps).count()
        chk("Draft payslips populated", ps_cnt >= 20, f"count={ps_cnt}")

        rec_cnt = Recruitment.objects.filter(title__startswith="DEMO ").count()
        cand_cnt = Candidate.objects.filter(email__startswith="demo.candidate").count()
        chk("Recruitment & candidates populated", rec_cnt >= 20 and cand_cnt >= 100, f"openings={rec_cnt} candidates={cand_cnt}")

        ast_cnt = Asset.objects.filter(asset_tracking_id__startswith="DEMO-AST-").count()
        chk("Assets populated", ast_cnt >= 80, f"count={ast_cnt}")

        tkt_cnt = Ticket.objects.filter(title__startswith="DEMO Ticket").count()
        chk("Helpdesk tickets populated", tkt_cnt >= 60, f"count={tkt_cnt}")

        prj_cnt = Project.objects.filter(title__startswith="DEMO Project").count()
        chk("Projects populated", prj_cnt >= 12, f"count={prj_cnt}")

        if any(not ok for _, ok, _ in checks):
            raise SystemExit(1)

    def _report(self):
        User = get_user_model()
        report = {
            "companies": Company.objects.count(),
            "departments": Department.objects.count(),
            "job_positions": JobPosition.objects.count(),
            "users_total": User.objects.count(),
            "employees_total": Employee.objects.count(),
            "demo_employees": Employee.objects.filter(badge_id__startswith="DEMO-").count(),
            "attendance_total": Attendance.objects.count(),
            "leave_types": LeaveType.objects.count(),
            "leave_allocations": AvailableLeave.objects.count(),
            "leave_requests": LeaveRequest.objects.count(),
            "contracts": Contract.objects.count(),
            "payslips_draft": Payslip.objects.filter(status="draft").count(),
            "payslips_paid": Payslip.objects.filter(status="paid").count(),
            "recruitments": Recruitment.objects.count(),
            "candidates": Candidate.objects.count(),
            "interviews": InterviewSchedule.objects.count(),
            "onboarding_candidates": CandidateStage.objects.count(),
            "offboarding_employees": OffboardingEmployee.objects.count(),
            "assets": Asset.objects.count(),
            "asset_assignments": AssetAssignment.objects.count(),
            "helpdesk_tickets": Ticket.objects.count(),
            "helpdesk_comments": Comment.objects.count(),
            "pms_objectives": Objective.objects.count(),
            "pms_employee_objectives": EmployeeObjective.objects.count(),
            "pms_feedbacks": Feedback.objects.count(),
            "projects": Project.objects.count(),
            "tasks": Task.objects.count(),
            "timesheets": TimeSheet.objects.count(),
            "document_requests": DocumentRequest.objects.count(),
            "documents": Document.objects.count(),
            "surveys": Survey.objects.count(),
            "manifest_exists": MANIFEST_PATH.exists(),
            "demo_accounts_exists": ACCOUNTS_PATH.exists(),
        }
        self.stdout.write(json.dumps(report, indent=2))


def models_f(name: str):
    from django.db.models import F
    return F(name)
