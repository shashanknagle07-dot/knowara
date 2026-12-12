# KNOWORA — Full-stack website

KNOWORA is an educational website for age-appropriate body literacy, puberty, relationships, consent, sexual health awareness, online safety, harassment prevention and support resources. The black/charcoal and crimson-red visual design and existing multi-page content are retained.

## What's included

- Existing 25-page KNOWORA static front end, styles and external educational image references.
- Django backend with registration, sign-in and sign-out using secure password hashing and server-side sessions.
- Student profile with minimal fields (username, optional email, display name and learning band).
- Server-side lesson progress saved per account.
- Assessment scored on the server; the browser cannot choose its own score.
- Certificate issuance only after all four learning modules are complete and a passing assessment (80%+) exists.
- Unique certificate IDs and cross-device public verification endpoint.
- Django admin for student profiles, progress, assessment attempts and certificate revocation.
- SQLite for local development; PostgreSQL through `DATABASE_URL` for production.

## Run locally (Windows PowerShell)

1. Install Python 3.11+.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

4. Run migrations and create an admin account:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

5. Open `http://127.0.0.1:8000/` and choose **Student Portal**. Admin: `http://127.0.0.1:8000/admin/`.

Linux/macOS activation: `source .venv/bin/activate`.

## API

- `GET /api/csrf/` — CSRF cookie/token bootstrap.
- `POST /api/register/` — create learner account and sign in.
- `POST /api/login/` / `POST /api/logout/` — session authentication.
- `GET /api/me/` — current learner, progress, best score and certificate state.
- `POST /api/progress/` — `{ "lesson_key": "body-literacy", "completed": true }`.
- `POST /api/assessment/` — submit five integer answers; score is computed server-side.
- `POST /api/certificate/` — issue or return certificate when eligibility conditions are met.
- `GET /api/verify/KNW-XXXXXXXXXX/` — public certificate verification.

## Deployment

A `render.yaml` blueprint is included as a starting point for Render + PostgreSQL. Production startup refuses the development fallback secret; set a generated `DJANGO_SECRET_KEY`, `DEBUG=0`, and the real host in `ALLOWED_HOSTS`. The proxy HTTPS header, secure session/CSRF cookies and HSTS are enabled in production mode. Review the selected hosting plan and database cost before deployment. Configure a real domain, HTTPS, backups, email delivery, monitoring, rate limiting and a production secret before launch. Set `DEBUG=0` and `ALLOWED_HOSTS` to the actual domain. Do not deploy using the development secret.

## Important scope / launch safeguards

This is a deployable starter implementation, not a claim that a live production service has been provisioned. You still need to create hosting/database accounts, configure environment secrets and deploy it. Email verification, password-reset email delivery, login rate limiting, account deletion workflows and a formal retention schedule are not configured yet. Add and test these before allowing public signups.

The certificate is a **platform certificate of completion**, not an accredited school/college qualification. Verification confirms that a record exists in the KNOWORA database; it does not certify professional competence.

Because the audience includes minors and the subject matter is sensitive, public launch requires a privacy notice, data-retention/deletion process, safeguarding policy, appropriate parental/guardian and institutional consent flows where required, qualified medical/mental-health/legal review, moderated expert-contact workflow, and a security review. Avoid collecting sensitive disclosures in forms or unmoderated Q&A. The site is educational and is not an emergency, medical or legal service.

## External images

Existing pages reference educational images hosted by third parties. Confirm each image's licence, attribution requirements, hotlink policy and age appropriateness before public launch. Prefer self-hosted, licensed educational assets for reliability and privacy.


## Validation status for this package revision

- Python source compiles with `python -m compileall`.
- Front-end JavaScript passes `node --check`.
- All 25 HTML pages have their referenced local relative assets present.
- Django integration tests are included in `learning/tests.py`; run them with `python manage.py test` after installing `requirements.txt`.
- Runtime Django tests and a live deployment were not completed in the build environment because package installation could not reach the Python package index. Do not treat this archive as a production-certified launch until those tests and the safeguarding/security reviews above are complete.
