# FPHL Core

An Arabic-first academic site for the Forensic Phonetics and Linguistics program. Visitors can explore the curriculum, read research abstracts, download publications, and find the current admissions requirements. The English overview links to the original Arabic program material.

## Local development

Use Python 3.12 or later in a virtual environment.

```powershell
python -m pip install -r requirements.txt
$env:DJANGO_DEBUG = '1'
python manage.py migrate
python manage.py runserver
```

Open [the local site](http://127.0.0.1:8000). Run `python manage.py createsuperuser` for access to the editor at `/admin/`. Add subjects with year and term values, mark selected subjects for the homepage, and enter admissions dates, requirements, documents, and a public application link.

Run `docker compose up --build` for a loopback preview with a named data volume.

## Configuration and data

- `PUBLIC_CONTACT_EMAIL` controls the public footer address. The email link is hidden when the variable is empty.
- `SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and `DJANGO_CSRF_TRUSTED_ORIGINS` are deployment settings. Use `DJANGO_DEBUG=1` for local development.
- `FPHL_DB_PATH` and `MEDIA_ROOT` override the SQLite and media paths. Back up both before updating an existing deployment.

The first migration describes the archived tables. For a verified legacy database with all those tables already present, back up the database and use `python manage.py migrate --fake-initial`. A second migration adds the admissions fields. Existing rich-text values are stored as text and sanitized when rendered.

```sh
python manage.py test
python manage.py check
```
