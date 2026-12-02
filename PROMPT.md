# FPHL Core

Maintain the Arabic-first forensic phonetics and linguistics program website. Django serves right-to-left templates for the homepage, admissions, research, program subjects, team, and events. Staff manage content through Django Admin. landing/models.py owns the existing SQLite schema and admissions fields. Keep legacy content migrations compatible.

Use the shared editorial layout and CSS. Keep content factual and use empty states when staff records are unavailable. Display the address from PUBLIC_CONTACT_EMAIL only if configured. Sanitize rich content through landing/templatetags/editorial.py. Test route rendering, admissions dates, research downloads, and RTL on mobile.
