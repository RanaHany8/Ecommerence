# Production Deployment: Render + Vercel

## 1. Push the project to GitHub

Initialize Git if needed:

```bash
cd /home/rana/Downloads/Ecommerce-Django-angular--Project-main
git init
git add .
git commit -m "Prepare project for production deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Do not upload `backend/venv`, `backend/.env`, `backend/db.sqlite3`, or `node_modules`.

## 2. Create the PostgreSQL database on Render

1. Open Render Dashboard -> New -> PostgreSQL.
2. Name it `shopsphere-db`.
3. Choose the Free plan if available.
4. Copy the **Internal Database URL** for a web service deployed in the same Render account.

## 3. Deploy the Django backend on Render

1. Open Render Dashboard -> New -> Web Service.
2. Connect the GitHub repository.
3. Configure:

| Setting | Value |
|---|---|
| Name | `shopsphere-api` |
| Root Directory | `backend` |
| Runtime | `Python 3` |
| Build Command | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` |
| Start Command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |

4. Add these environment variables:

| Key | Value |
|---|---|
| `SECRET_KEY` | Generate with `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DEBUG` | `0` |
| `DATABASE_URL` | The Render PostgreSQL Internal Database URL |
| `ALLOWED_HOSTS` | `shopsphere-api.onrender.com` |
| `CORS_ALLOW_ALL_ORIGINS` | `0` |
| `CORS_ALLOWED_ORIGINS` | `https://YOUR-PROJECT.vercel.app` |
| `CSRF_TRUSTED_ORIGINS` | `https://shopsphere-api.onrender.com,https://YOUR-PROJECT.vercel.app` |
| `CLOUDINARY_CLOUD_NAME` | Your Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Your Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Your Cloudinary API secret |
| `EMAIL_HOST_USER` | Your email username, if activation email is used |
| `EMAIL_HOST_PASSWORD` | Your email app password, if activation email is used |

5. Deploy and verify:

```text
https://shopsphere-api.onrender.com/api/products/
https://shopsphere-api.onrender.com/swagger/
```

If Render does not provide PostgreSQL Internal Database URL, use the External Database URL. Do not commit it to Git.

## 4. Set the Angular production API URL

After the backend URL exists, edit:

```text
frontend/src/environments/environment.prod.ts
```

Replace:

```ts
apiUrl: 'https://YOUR-BACKEND-NAME.onrender.com/api'
```

For example:

```ts
apiUrl: 'https://shopsphere-api.onrender.com/api'
```

Commit and push this change.

## 5. Deploy Angular on Vercel

1. Open Vercel Dashboard -> Add New -> Project.
2. Import the GitHub repository.
3. Configure:

| Setting | Value |
|---|---|
| Framework Preset | Angular |
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist/ecommerce-frontend/browser` |
| Install Command | `npm install` |

4. Deploy.
5. Copy the Vercel URL, for example:

```text
https://YOUR-PROJECT.vercel.app
```

## 6. Finalize CORS

In Render -> Environment, set:

```text
CORS_ALLOWED_ORIGINS=https://YOUR-PROJECT.vercel.app
CSRF_TRUSTED_ORIGINS=https://YOUR-PROJECT.vercel.app,https://shopsphere-api.onrender.com
ALLOWED_HOSTS=shopsphere-api.onrender.com
```

If Vercel assigns a preview URL, add that full HTTPS origin to `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS`, or use the production domain as the CV demo URL.

Redeploy the backend after changing environment variables.

## 7. Put links in your CV

- Live Demo: `https://YOUR-PROJECT.vercel.app`
- API: `https://shopsphere-api.onrender.com/api`
- Swagger: `https://shopsphere-api.onrender.com/swagger/`
- GitHub: `https://github.com/YOUR_USERNAME/YOUR_REPOSITORY`

## Local commands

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
python manage.py migrate
python manage.py runserver
```
