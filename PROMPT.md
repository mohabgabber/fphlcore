# FPHL Core

Maintain the Arabic-first forensic phonetics and linguistics program website. Django serves right-to-left templates for the homepage, admissions, research, program subjects, team, and events. Staff manage content through Django Admin. landing/models.py owns the existing SQLite schema and admissions fields. Keep legacy content migrations compatible.

Use the shared editorial layout and CSS. Keep content factual and use empty states when staff records are unavailable. Display the address from PUBLIC_CONTACT_EMAIL only if configured. Sanitize rich content through landing/templatetags/editorial.py. Test route rendering, admissions dates, research downloads, and RTL on mobile.

Keep the public routes at the site root and the learning routes under `/dashboard/`. The `learning` app owns topics, articles, bookmarks, quizzes, questions, and attempts. It uses the existing Django user model, SQLite database, and Django Admin. Allauth handles email verification, sign-in, password resets, and optional authenticator-app MFA from `/dashboard/accounts/`. Staff use the same sign-in flow. Keep session cookies and auth mutations protected by Django CSRF and production HTTPS.

Keep the learning and account interface English-first and left-to-right. The workspace middleware sets English for Django and allauth on these routes, while author-provided learning content can use either text direction. Keep the public program's Arabic layout and its English overview. Style allauth through the shared layout and elements; preserve its form actions, fields, CSRF tokens, and MFA behavior.

Keep drafts and private quizzes outside unauthorized querysets. Use the same access rule on listings, grading, answer review, and question media. Keep media in the private storage root and keep score history scoped to its owner. Grade on the server, retain the submitted result, and award XP on the first pass. SQLite write transactions and the submission key protect single-attempt and first-pass behavior during retries. Run the combined test suite and verify migrations before shipping. Use a single app image and persistent SQLite and media storage.

Keep Mohab Gabber's author credit and Email, LinkedIn, and GitHub links in the public-facing interface footer.
