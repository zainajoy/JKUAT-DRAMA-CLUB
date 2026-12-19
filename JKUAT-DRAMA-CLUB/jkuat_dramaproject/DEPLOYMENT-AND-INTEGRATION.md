# JKUAT Drama Club — Integrated Update and Deployment Guide

This package is an overlay for the existing Django project. It preserves your local database, `.env`, uploaded media and virtual environment. **Do not replace those folders/files.**

## What's included in this update

- Member notifications for membership decisions, committee candidacy updates, task assignments and event registration.
- Committee candidacy workflow: approved members apply; the Chairperson or a technical administrator reviews, shortlists, rejects or approves; approval creates the appointment and applies the existing role permissions.
- Event registration for approved members, personal event-pass references and committee attendance/check-in records.
- Searchable/filterable committee member directory and a permission-protected CSV export.
- Dashboard and navigation links for the new member services.
- Admin screens for notifications, committee applications and event registrations.
- Migration `0017_member_services`.
- Production deployment configuration for PostgreSQL, WhiteNoise, Gunicorn and Render.

## Important product rules retained

- The public landing page remains viewable by visitors. The dashboard and account-specific areas require sign-in.
- Signup creates an account and redirects to the personal dashboard; it does not create club membership.
- Members apply for membership from their dashboard. Committee approval unlocks member access independently of payment.
- Student identity must be checked against official JKUAT records before membership approval.
- Committee appointments remain separate from ordinary membership. A candidate is not appointed until an authorised reviewer approves the application.
- Task management remains limited to Chairperson, Vice Chairperson, Secretary and Organising Secretary.
- The M-Pesa page remains a placeholder; production payment processing and callback reconciliation are not included in this update.

## Integrate on Windows / Git Bash

1. Stop the Django server with `Ctrl+C`.
2. Make a fresh backup of `db.sqlite3` and your project folder. Keep `.env`, `db.sqlite3`, `media/` and `.venv/` untouched. If `static/css/site-backup.css` still exists from earlier debugging, preserve it outside the static directory so it is not published as a website asset: `mkdir -p backups && mv static/css/site-backup.css backups/site-backup.css`. The old `dramaapp/requirments` file is misspelled and obsolete; the correct dependency file in this update is the project-root `requirements.txt`. You may preserve the old one outside the app: `mkdir -p backups && if [ -f dramaapp/requirments ]; then mv dramaapp/requirments backups/legacy-requirments.txt; fi`.
3. Extract this ZIP into the outer repository folder, next to the inner `JKUAT-DRAMA-CLUB` folder.
4. From the actual Django project root (the folder containing `manage.py`), run these commands. Adjust the relative path only if you extracted the ZIP elsewhere:

```bash
cp -r ../../JKUAT-Drama-Club-Integrated-Update/dramaapp/. dramaapp/
cp -r ../../JKUAT-Drama-Club-Integrated-Update/templates/. templates/
cp -r ../../JKUAT-Drama-Club-Integrated-Update/static/. static/
cp ../../JKUAT-Drama-Club-Integrated-Update/jkuat_dramaproject/settings.py jkuat_dramaproject/settings.py
cp ../../JKUAT-Drama-Club-Integrated-Update/requirements.txt requirements.txt
cp ../../JKUAT-Drama-Club-Integrated-Update/runtime.txt runtime.txt
cp ../../JKUAT-Drama-Club-Integrated-Update/Procfile Procfile
cp ../../JKUAT-Drama-Club-Integrated-Update/build.sh build.sh
cp ../../JKUAT-Drama-Club-Integrated-Update/render.yaml render.yaml
cp ../../JKUAT-Drama-Club-Integrated-Update/DEPLOYMENT-AND-INTEGRATION.md DEPLOYMENT-AND-INTEGRATION.md
```

**Do not copy the ZIP's `.env.example` over your real `.env`.** Use it only as a reference. Do not copy any `db.sqlite3`, `media/`, `.venv/` or `staticfiles/` from an update package.

5. Update packages in the active virtual environment:

```bash
python -m pip install -r requirements.txt
```

6. Run verification and migrations:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test dramaapp.tests --verbosity 2
python manage.py collectstatic --noinput
```

7. Start locally:

```bash
python manage.py runserver
```

## Hosting on Render

1. Push the integrated code to your GitHub repository after local checks pass.
2. In Render, create a Blueprint from the repository and review `render.yaml`. It provisions a PostgreSQL database and a Python web service.
3. Configure SMTP environment variables if you want password-reset and other email delivery. The console email backend is only for local DEBUG mode.
4. Set `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` to the final domain. Keep HTTPS enabled.
5. Create the first technical administrator using Render Shell: `python manage.py createsuperuser`.
6. Upload media to a persistent object-storage service before relying on production uploads. Render's local filesystem is not a durable media store across deploys.
7. Test signup, login, password reset email, membership approval, committee approval, event registration, attendance and all permission boundaries on the hosted site.

## Production caveats

- The current SQLite database is for local development. The Render blueprint uses a separate PostgreSQL database; existing SQLite records are not automatically transferred. Plan and verify a data migration before launch if you need to preserve current member/event records.
- Production media storage (S3-compatible or equivalent) still needs to be configured.
- M-Pesa production payments are not enabled. The current payment page is intentionally not represented as a working payment gateway.
- The update is not considered production-verified until the integration commands and live smoke tests pass on your machine and hosted environment.
