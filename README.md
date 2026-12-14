# Starclinch Notify

Full-stack notification control plane for the Starclinch backend assignment.

## Submission

| Item | Link / details |
| --- | --- |
| GitHub repo | https://github.com/PremchandraYadav/starclinch-notify |
| Admin login | `admin` / `admin1234` |
| Demo user | `demo` / `demo1234` |
| Triggers built | `login`, `logout`, `inactive_1d`, `inactive_1w`, `password_reset` |
| Channels | WhatsApp (Meta sandbox), Email (Resend), Web Push (OneSignal) |
| Live backend (Render) | _add after deploy_ |
| Live frontend (Vercel) | _add after deploy_ |
| Walkthrough video | _add Loom / Drive / YouTube unlisted link_ |

Admins manage **triggers × channels** from one table. When something happens on the site (login, logout, inactive user, password reset), the backend sends on **WhatsApp**, **Email**, and **Web Push** using the templates stored in that table — not by opening Meta / Postmark / OneSignal dashboards.

| Layer | Stack | Deploy target |
| --- | --- | --- |
| Backend | Django + DRF + SimpleJWT | Render |
| Frontend | Next.js 14 (App Router) | Vercel |

---

## Demo logins

After `bootstrap_demo`:

| User | Password | Role |
| --- | --- | --- |
| `admin` | `admin1234` | Staff — Notification Settings |
| `demo` | `demo1234` | Regular user |

---

## Triggers included

| Slug | When it fires |
| --- | --- |
| `login` | `POST /api/auth/login/` |
| `logout` | `POST /api/auth/logout/` |
| `inactive_1d` | `python manage.py check_inactive_users` (cron) |
| `inactive_1w` | same cron, or Dashboard → “Fire inactive 1 week” |
| `password_reset` | Forgot-password page / `POST /api/auth/password-reset/` |

Login + logout ship with all three channels **enabled** and sample copy. Inactive-1-week is also enabled for Task B. Toggle / edit anything from the admin table.

---

## Local setup

### 1. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # already fine for dry-run
python manage.py migrate
python manage.py bootstrap_demo
python manage.py runserver
```

API: `http://127.0.0.1:8000` · health: `/api/health/`

### 2. Frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
```

App: `http://localhost:3000`

---

## Environment variables

### Backend (`backend/.env`)

| Var | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret |
| `DEBUG` | `True` locally |
| `ALLOWED_HOSTS` | comma-separated hosts |
| `CORS_ALLOWED_ORIGINS` | frontend origins |
| `NOTIFICATION_DRY_RUN` | `True` = log payloads, don’t hit real APIs |
| `WHATSAPP_ACCESS_TOKEN` / `PHONE_NUMBER_ID` | Meta WhatsApp sandbox |
| `EMAIL_PROVIDER` | `resend` (default) or `postmark` |
| `RESEND_API_KEY` / `EMAIL_FROM` | Resend |
| `POSTMARKAPP_TOKEN` / `POSTMARK_FROM_EMAIL` | if using Postmark |
| `ONESIGNAL_APP_ID` / `ONESIGNAL_REST_API_KEY` | Web Push |
| `DATABASE_URL` | set automatically on Render Postgres |

**Email provider used in this build:** Resend (free tier). Switch with `EMAIL_PROVIDER=postmark` if you prefer Postmark.

### Frontend (`frontend/.env.local`)

| Var | Purpose |
| --- | --- |
| `NEXT_PUBLIC_API_URL` | Django base URL (no trailing slash) |
| `NEXT_PUBLIC_ONESIGNAL_APP_ID` | same OneSignal app id |

---

## Sandbox wiring (real delivery)

1. Set `NOTIFICATION_DRY_RUN=False` once keys are filled.
2. **WhatsApp** — Meta developer app → WhatsApp → temporary token + phone number id; add your phone to the test recipient list; put phone on the user profile (Dashboard).
3. **Email** — Resend (or Postmark) API key + verified from-address.
4. **Web Push** — OneSignal web app → put app id in both backend + frontend env; REST API key on backend; click “Enable Web Push” on the dashboard.

Until keys are set, dry-run still writes `NotificationLog` rows so the admin log and toast stay useful for demos.

---

## Admin panel (assignment Task A–C)

1. Log in as `admin`.
2. Open **Notification Settings**.
3. Per cell: **Create / Edit**, **Test send**, **on/off toggle**.
4. WhatsApp cell also has **Sync** (draft → pending → approved) for the sandbox UX described in the brief.

---

## Deploy

### Backend → Render

- Root directory: `backend`
- Build command: `./build.sh` (or `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate`)
- Start: `gunicorn config.wsgi:application`
- Add env vars from `.env.example`
- Add free Postgres and set `DATABASE_URL`
- Set `CORS_ALLOWED_ORIGINS` to your Vercel URL
- Optional cron job: `python manage.py check_inactive_users` daily

### Frontend → Vercel

- Root directory: `frontend`
- Framework: Next.js
- `NEXT_PUBLIC_API_URL=https://YOUR-RENDER-URL`
- `NEXT_PUBLIC_ONESIGNAL_APP_ID=...`

---

## API map (short)

```
POST /api/auth/register/
POST /api/auth/login/          → fires login
POST /api/auth/logout/         → fires logout
GET  /api/auth/me/
PATCH /api/auth/me/
POST /api/auth/push-subscribe/
POST /api/auth/password-reset/ → fires password_reset

GET  /api/notifications/triggers/
POST /api/notifications/triggers/
PATCH /api/notifications/templates/:id/
POST /api/notifications/templates/:id/toggle/
POST /api/notifications/templates/:id/sync/
POST /api/notifications/templates/:id/test/
POST /api/notifications/fire/:slug/
GET  /api/notifications/logs/
```

---

## Walkthrough video checklist

1. Admin login → Notification Settings table  
2. Edit Login email body → Test send  
3. Toggle a channel off / on  
4. Log out (logout trigger) → log back in (login trigger)  
5. Fire inactive_1w from dashboard  
6. Show WhatsApp / inbox / browser notification (or dry-run log if keys not set)

---

## Project layout

```
backend/          Django project
  accounts/       auth, profile, push subscribe
  notifications/  triggers, templates, channel clients, dispatcher
frontend/         Next.js UI + admin table
```
