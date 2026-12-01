# Malchetra Group website

Django website for Malchetra Group, the parent organisation of ApnaServo, DudeWebAgency and Jholzo.
Custom HTML, CSS and vanilla JavaScript only (no frontend frameworks). Companies and contact
enquiries are managed in Django Admin.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # set DJANGO_SECRET_KEY; keep DJANGO_DEBUG=True for local work
python manage.py migrate
python manage.py seed_companies   # ApnaServo + DudeWebAgency + Jholzo (safe to re-run)
python manage.py createsuperuser
python manage.py runserver
```

Site: http://127.0.0.1:8000/ | Admin: http://127.0.0.1:8000/admin/ | Tests: `python manage.py test`

## Managing content (Django Admin)

**Add a company:** Admin > Companies > Add. Fill name, industry, short description, optional
detailed description, website URL, logo, accent colour and display order, then tick *Is active*.
It appears on the homepage, Our Companies page and footer automatically. Untick *Is active* to
hide one. No template changes needed.

**Enquiries:** Admin > Contact enquiries. Submissions are stored and can be filtered and given a
status (New, In progress, Resolved, Archived).

**Contact details and social links:** set `CONTACT_EMAIL`, `CONTACT_PHONE`, `CONTACT_ADDRESS` and
`SOCIAL_*` in `.env`. While blank, the site shows clearly marked placeholders.

## Information still needed

- Real brand colours for the companies (accent colours are placeholders).
- Full office address (Guwahati is shown for now).
- Social media links.
- Founding story, founding year and leadership details for the About page (marked placeholders).
- Final approval of the company descriptions and site copy.

## Notes on behaviour

- **Email notifications are not implemented.** Enquiries are saved to the database only. To add
  notifications, configure an SMTP backend (`DJANGO_EMAIL_BACKEND` and Django's `EMAIL_*` settings)
  and call `send_mail` in `core/views.py` after `form.save()`.
- The contact form has CSRF protection, server-side validation and a hidden honeypot field.
  There is no rate limiting; add one (for example at the proxy) before heavy public traffic.
- Fonts (Manrope, Inter) load from Google Fonts, with system fallbacks.
- Malchetra logo variants live in `static/images/logo/`: the horizontal mark is used in the header,
  the stacked mark on the About page, the reversed mark in the footer, and the symbol-only mark as
  the favicon.
- `static/images/og-image.png` is a simple generated placeholder; replace it with a designed asset.

## Deployment checklist

1. Set environment variables: `DJANGO_DEBUG=False`, a long random `DJANGO_SECRET_KEY`,
   `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS=https://yourdomain`, `SITE_URL`.
2. Database: set `DB_ENGINE=postgresql` plus the `DB_*` values, and `pip install "psycopg[binary]"`.
3. `python manage.py migrate && python manage.py collectstatic --noinput`.
4. Run with a WSGI server, e.g. `gunicorn config.wsgi`, behind HTTPS. Set `DJANGO_BEHIND_PROXY=True`
   if the proxy sets `X-Forwarded-Proto`.
5. Static files are served and compressed by WhiteNoise. **Uploaded media (company logos) is only
   served by Django in debug mode.** In production, serve `/media/` from your web server or move to
   object storage.
6. Run `python manage.py check --deploy`.

## Structure

    config/            settings (env-driven), urls
    core/              models (Company, ContactEnquiry), views, forms, admin, sitemap, tests
    templates/         base.html, includes/ (navbar, footer, company_row, rings), pages/
    static/css/        style.css (tokens + components), responsive.css, animations.css
    static/js/main.js  menu, header state, scroll reveal, form enhancement
