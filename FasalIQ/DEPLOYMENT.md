# Deployment Guide (Neon PostgreSQL + Render + Vercel)

Follow these steps in exact order to deploy FasalIQ live on the internet.

---

## Step 1: Push Project to GitHub

1. Create a new empty repository on GitHub (e.g., `fasaliq`).
2. Extract `FasalIQ_Complete_Project.zip` and open the `FasalIQ` folder in VS Code.
3. Run:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: FasalIQ full-stack application"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/fasaliq.git
   git push -u origin main
   ```
   > Confirm `.env` files are **NOT** pushed (`.gitignore` excludes them automatically).

---

## Step 2: Create Hosted PostgreSQL Database (Neon)

1. Go to [neon.tech](https://neon.tech) and create a free project named `fasaliq-db`.
2. Copy the **Connection String** (PostgreSQL format):
   ```
   postgresql://USER:PASSWORD@ep-xxxx.region.aws.neon.tech/neondb?sslmode=require
   ```
3. Save this securely — you will paste it into Render as `DATABASE_URL`.

---

## Step 3: Deploy Backend on Render

1. Go to [render.com](https://render.com) → **New +** → **Web Service**.
2. Connect your GitHub `fasaliq` repository.
3. Configure the service (matching `backend/render.yaml`):
   - **Name:** `fasaliq-backend`
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:**
     ```bash
     pip install -r requirements.txt && python -m app.ml.train_model
     ```
   - **Start Command:**
     ```bash
     uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - **Health Check Path:** `/api/health`
4. Add **Environment Variables** in Render:

| Key | Value |
|---|---|
| `ENVIRONMENT` | `production` |
| `DEBUG` | `false` |
| `PYTHON_VERSION` | `3.11.9` |
| `SECRET_KEY` | Strong random 32+ char string |
| `JWT_ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` |
| `DATABASE_URL` | Your Neon PostgreSQL connection string (`?sslmode=require`) |
| `ALLOWED_ORIGINS` | Your Vercel URL (add after Step 4, e.g. `https://fasaliq.vercel.app`) |
| `SEED_ADMIN_EMAIL` | Your chosen admin email |
| `SEED_ADMIN_PASSWORD` | Strong admin password |
| `SEED_FARMER_EMAIL` | Demo farmer email |
| `SEED_FARMER_PASSWORD` | Strong demo farmer password |

5. Deploy! Once live, verify:
   - `https://YOUR-BACKEND.onrender.com/api/health` returns `"status": "ok"` and `"database": "connected"`.
   - `https://YOUR-BACKEND.onrender.com/docs` opens Swagger UI.
6. Run **migrations & initial seed** (via Render Shell or from your local terminal temporarily pointing `DATABASE_URL` to Neon):
   ```bash
   alembic upgrade head
   python -m app.database.seed
   ```

---

## Step 4: Deploy Frontend on Vercel

1. Go to [vercel.com](https://vercel.com) → **Add New Project**.
2. Import your GitHub `fasaliq` repository.
3. Configure settings:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
4. Add **Environment Variable**:

| Key | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://YOUR-BACKEND.onrender.com/api` |

   *(Note: FasalIQ's API client handles URLs with or without trailing `/api` automatically.)*
5. Click **Deploy**.
   `frontend/vercel.json` automatically configures React Router SPA fallback rewrites so refreshing nested routes like `/recommendations` or `/admin/crops` works cleanly.

---

## Step 5: Final CORS Wiring

1. Copy your deployed Vercel URL (e.g. `https://fasaliq.vercel.app`).
2. Update `ALLOWED_ORIGINS` on Render to include it (no trailing slash!):
   ```
   https://fasaliq.vercel.app
   ```
3. Redeploy / restart the Render backend.
4. Test registering a farmer, logging in, generating an AI crop recommendation, and checking `/admin`!

---

## Environment Variable Checklist

### Backend (Render)
- [ ] `DATABASE_URL`
- [ ] `SECRET_KEY`
- [ ] `ENVIRONMENT=production`
- [ ] `DEBUG=false`
- [ ] `ALLOWED_ORIGINS`
- [ ] `JWT_ALGORITHM=HS256`
- [ ] `ACCESS_TOKEN_EXPIRE_MINUTES=1440`
- [ ] `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD`

### Frontend (Vercel)
- [ ] `VITE_API_BASE_URL`
