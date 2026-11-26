# Northstar CRM

A role-aware Customer Relationship Management application built with Django, server-rendered templates, Bootstrap 5, and Chart.js.

## Requirements

- Python 3.12 or newer
- MySQL 8+ for a shared deployment (SQLite is selected automatically when `DB_NAME` and `DB_USER` are not configured)

## Setup and run (Windows PowerShell)

From the project directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`: set a unique `SECRET_KEY` and `DEBUG`. Leave the `DB_*` values blank to use local SQLite, or provide `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` for MySQL. The `.env` file is loaded automatically and is excluded from version control.

```powershell
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The seeded local demo accounts are:

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `DemoAdmin123!` |
| Sales Manager | `manager` | `DemoManager123!` |
| Sales Executive | `executive` | `DemoExec123!` |
| Support Agent | `support` | `DemoSupport123!` |

Change or remove these demo credentials before exposing the application beyond a local development environment.

## Tests and utility commands

```powershell
python manage.py test
python manage.py send_task_reminders
```

The reminder command uses Django's configured email backend. The default development backend prints mail to the console; set `EMAIL_BACKEND` and mail settings in `.env` for delivery.

## Modules

- `accounts`: custom role-bearing user, sign-in/out, and admin-only user creation
- `customers`: customer/contact records and customer profiles with related CRM history
- `leads`: lead ownership, CSV import, assignment, and qualified-lead conversion
- `opportunities`: sales stages and pipeline totals
- `activities`: tasks, calls, meetings, overdue status, and email reminders
- `tickets`: support tickets and status-change audit history
- `reports`: role-aware dashboard charts and CSV exports

All form submissions use Django CSRF protection and model/form validation. Report exports are restricted to Admin and Sales Manager roles.
