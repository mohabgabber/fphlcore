# FPHL Core

Maintain this Arabic-language Django website for an academic program in forensic phonetics and linguistics. The landing app serves study information, research, events, and application information. It contains the site's content models, views, and templates. The fphlcore package holds Django settings and routing.

Use requirements.txt and manage.py for local development. Dockerfile, docker-compose.yml, nginx/, and deploy/prod.py capture the archived deployment layout. Verify URL rendering and right-to-left layouts with local settings and sample content.

Set PUBLIC_CONTACT_EMAIL in the runtime environment to a public-facing mailbox. The footer hides the email link when the setting is empty.
