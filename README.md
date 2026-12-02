# FPHL Core

FPHL Core combines the Arabic-first academic site for the Forensic Phonetics and Linguistics program with a signed-in learning section. The public site at `/` covers curriculum, admissions, research, the team, and events. The English overview remains at `/en/`.

The learning dashboard and account pages under `/dashboard/` use English for navigation and controls. Learners can read and save published articles, take standalone or article-linked multiple-choice quizzes, review their scores, and earn XP for the signed-in leaderboard. Each quiz can restrict access to assigned learners, allow a single attempt, or limit answer review. Quiz questions can include audio, video, or an image. Staff manage all learning content under **Learning** in the same Django Admin used for the public site.

## Local development

Use Python 3.12 or later in a virtual environment.

```powershell
python -m pip install -r requirements.txt
$env:DJANGO_DEBUG = '1'
python manage.py migrate
python manage.py runserver
```

Open [the program site](http://127.0.0.1:8000) or [the learning dashboard](http://127.0.0.1:8000/dashboard/). Run `python manage.py createsuperuser` to create an editor account, then sign in at `/admin/` with that account. The local server prints email-verification and password-reset links to its console. The same login and session work for the dashboard and, for staff, the admin.

To publish learning material, add a topic, add and publish an article, then add a quiz with at least one question. Select the optional article when the quiz belongs to a lesson. Set access, answer visibility, and retakes before publishing.

Run `docker compose up --build` for a loopback preview. This builds one image and keeps SQLite and the two media directories in the `preview-data` volume. The default image command applies migrations and starts Gunicorn. Keep a single running application container per SQLite database.

## Configuration and data

- `PUBLIC_CONTACT_EMAIL` controls the public footer address. The email link is hidden when the variable is empty.
- Set a production `SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and any required `DJANGO_CSRF_TRUSTED_ORIGINS`. Use `DJANGO_DEBUG=1` locally. Production uses secure cookies and redirects HTTP to HTTPS. When an HTTPS reverse proxy overwrites `X-Forwarded-Proto` and only it can reach the app, set `DJANGO_TRUST_HTTPS_PROXY=1`. Serve the existing program's public uploads from `MEDIA_ROOT` at `/media/` through the ingress. The app image serves static assets.
- Set `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, and `DEFAULT_FROM_EMAIL` for allauth verification and reset mail. SMTP defaults to port 587 with STARTTLS. Accounts can enable authenticator-app two-factor authentication and generate recovery codes.
- `FPHL_DB_PATH`, `MEDIA_ROOT`, and `PRIVATE_MEDIA_ROOT` override the shared SQLite path and the two media paths. Back up the database and both media locations before updating. Only the authenticated quiz media route serves files from `PRIVATE_MEDIA_ROOT`.

The learning migration adds tables alongside the public program and account tables. Apply it to the existing FPHL Core database using `python manage.py migrate`. For a verified legacy program database with all initial tables already present, back up the database and use `python manage.py migrate --fake-initial`. Existing rich-text values are sanitized when rendered. The dashboard starts with an empty catalog when there is no source data to import.

```sh
python manage.py test
python manage.py check
```
