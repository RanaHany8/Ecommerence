# Production Deployment: Render + Vercel

## 1. Push the project to GitHub

```bash
cd /home/rana/Downloads/Ecommerce-Django-angular--Project-main
git init
git add .
git commit -m "Prepare project for production deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Never commit `backend/.env`, `backend/venv`, `backend/db.sqlite3`, or `frontend/node_modules`.

## 2. Deploy Django on Render

Create a PostgreSQL database from **Render Dashboard -> New -> PostgreSQL** and copy its internal or external database URL.

Create a **Web Service** from the GitHub repository:

| Setting | Value |
|---|---|
| Root Directory | `backend` |
| Runtime | `Python 3` |
| Build Command | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` |
| Start Command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |

Set these environment variables:

| Key | Value |
|---|---|
| `SECRET_KEY` | Generate with `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `0` |
| `SECURE_SSL_REDIRECT` | `1` |
| `DATABASE_URL` | Render PostgreSQL URL |
| `ALLOWED_HOSTS` | `YOUR-BACKEND-NAME.onrender.com` |
| `CORS_ALLOW_ALL_ORIGINS` | `0` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:4200,https://YOUR-PROJECT.vercel.app` |
| `CSRF_TRUSTED_ORIGINS` | `https://YOUR-BACKEND-NAME.onrender.com,https://YOUR-PROJECT.vercel.app` |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name, if using Cloudinary |
| `CLOUDINARY_API_KEY` | Cloudinary API key, if using Cloudinary |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret, if using Cloudinary |
| `EMAIL_HOST_USER` | Optional SMTP username |
| `EMAIL_HOST_PASSWORD` | Optional SMTP app password |

Deploy, then verify:

- `https://YOUR-BACKEND-NAME.onrender.com/api/`
- `https://YOUR-BACKEND-NAME.onrender.com/swagger/`
- `https://YOUR-BACKEND-NAME.onrender.com/admin/`

## 3. Configure the Angular production API URL

Edit `frontend/src/environments/environment.prod.ts` and set:

```ts
apiUrl: 'https://YOUR-BACKEND-NAME.onrender.com/api'
```

After the backend URL is known, run:

```bash
cd frontend
npm install
npm run build
```

The production output is generated in `frontend/dist/ecommerce-frontend/browser`.

## 4. Deploy Angular on Vercel

1. Open **Vercel Dashboard -> Add New -> Project**.
2. Import the GitHub repository.
3. Configure:

| Setting | Value |
|---|---|
| Framework Preset | Angular |
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist/ecommerce-frontend/browser` |
| Install Command | `npm install` |

The existing `frontend/vercel.json` rewrites Angular routes to `index.html`.

Deploy and copy the final Vercel production URL, for example:

```text
https://YOUR-PROJECT.vercel.app
```

## 5. Finalize CORS

In Render environment settings, set the exact Vercel production origin:

```text
ALLOWED_HOSTS=YOUR-BACKEND-NAME.onrender.com
CORS_ALLOWED_ORIGINS=https://YOUR-PROJECT.vercel.app,http://localhost:4200
CSRF_TRUSTED_ORIGINS=https://YOUR-BACKEND-NAME.onrender.com,https://YOUR-PROJECT.vercel.app
```

Redeploy the Render service after changing environment variables. Vercel preview domains are also matched by the backend's existing `*.vercel.app` CORS regex, while exact domains are recommended for production.

## 6. Put the links in your CV

- Live Demo: `https://YOUR-PROJECT.vercel.app`
- API: `https://YOUR-BACKEND-NAME.onrender.com/api/`
- Swagger: `https://YOUR-BACKEND-NAME.onrender.com/swagger/`
- GitHub: `https://github.com/YOUR_USERNAME/YOUR_REPOSITORY`

## Local development

Frontend:

```bash
cd frontend
npm install
npm start
```

Backend:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```
