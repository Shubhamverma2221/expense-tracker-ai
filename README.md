# Expense Tracker AI

A personal expense tracker built with Python, Django, Django REST Framework and SQLite. Users can record expenses, create savings goals and recurring-expense records, import a CSV, and see spending summaries. The dashboard fits a ridge regression to up to eight completed seven-day periods per user. It estimates the next seven days after three periods with spending. Missing periods within the history count as zero. No expense data goes to an AI provider.

## Run locally

Install Python 3.10 or newer. On Windows, you can double-click `run.bat`; it uses the `py` launcher or `python` on PATH, installs the dependencies, and starts the app. Keep the terminal open while using the app.

Alternatively, from the project directory, create a virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, sign up and add an expense. On macOS or Linux, activate the environment with `source .venv/bin/activate` instead. Run the test suite with `python manage.py test`.

The default local database is `db.sqlite3`. Django creates it during migration; do not commit personal expense data. The default settings are for local development. For deployment, set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, and appropriate `DJANGO_ALLOWED_HOSTS`, and configure persistent storage and production security settings. The `.env.example` file is a reference; the application reads environment variables and does not automatically load this file.

Set DATABASE_URL in Render to a dedicated persistent PostgreSQL database with TLS and migration permissions. Startup runs migrations and refuses to use temporary SQLite on Render. Existing SQLite data is not imported. Configure backups with the database provider.

## Features

- Sign up, sign in, and access data scoped to the authenticated account.
- Add, edit, and delete expenses; add savings goals and recurring-expense records.
- Dashboard shows expense totals, the current month's total, and category summaries.
- Import a UTF-8 CSV through the interface or API. All rows are validated before saving in a database transaction. Files are limited to 1 MB and 5,000 data rows; validation errors identify the row when possible. Imports are not deduplicated.
- Authenticated REST endpoints support expenses, goals, recurring records, CSV import, and category/month summaries, including optional date filters.

## CSV example

Save this as a UTF-8 file and upload it from **Import expenses** after signing in. The four headers must appear exactly once; dates use `YYYY-MM-DD` and amounts must be positive.

```csv
date,description,amount,category
2026-01-05,Lunch,120.50,Food
2026-01-06,Bus,40.00,Travel
```

This is a small ETL example: extract rows from CSV, validate and convert values using the serializer, then load valid records into the configured database. If any row fails validation, no rows from that file are saved. Reimporting the same file creates duplicates.

## API

The API requires authentication using a Django session or HTTP Basic authentication. Use HTTPS for credentials in any real deployment. Available endpoints include:

| Endpoint | Purpose |
| --- | --- |
| `/api/expenses/` | List and create expenses; detail URLs support retrieve, update and delete. |
| `/api/goals/` | Manage savings goals. |
| `/api/recurring/` | Manage recurring-expense records. |
| `/api/import/` | POST a multipart upload in the `file` field. |
| `/api/summary/` | Return total, count, category totals and monthly totals. Optional `start` and `end` are ISO dates. |

Django's ORM generates database queries for aggregation and filtering. Expense records use a user/date index; each expense, goal and recurring record is associated with a user. Amounts use decimal fields instead of floating-point arithmetic.

## Scope and limitations

This is a small single-database application, not a distributed data platform. It does not implement PySpark, cloud pipelines, automatic duplicate detection, JSON file ingestion, or automated recurring payments. The UI uses Django templates, HTML and CSS; Python is the application language and SQLite is the local database. See [VIVA_AND_INTERVIEW_DEFENSE.md](VIVA_AND_INTERVIEW_DEFENSE.md) for an honest explanation of the design and [UPGRADE_ROADMAP.md](UPGRADE_ROADMAP.md) for possible future work.
