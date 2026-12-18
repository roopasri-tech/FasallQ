# FasalIQ – AI-Powered Market Intelligence and Sustainable Crop Planning System

**FasalIQ** is a full-stack B.Tech final-year project that helps farmers select the most suitable, profitable, and lower-risk crops **before cultivation** by combining machine learning, agronomic suitability rules, and market supply–demand intelligence.

> **Transparency Notice:** By default, FasalIQ uses clearly-labeled `SAMPLE_DEMO_DATA` for market prices, arrivals, and synthetic agronomic ML training data. It never misrepresents sample data as live market prices. Verified CSV exports or AGMARKNET API feeds can be integrated through the Admin CSV Upload module or `backend/app/services/agmarknet_adapter.py`. All predictions, profit estimates, and risk scores are analytical estimates and **not guaranteed future outcomes**.

---

## Tech Stack

- **Frontend:** React 18, Vite 6, Tailwind CSS 3, React Router 6, Axios, Recharts, Lucide React
- **Backend:** Python, FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT, Bcrypt, Alembic
- **Database:** PostgreSQL (local or Neon/Supabase hosted; SQLite fallback supported for quick tests)
- **AI / ML:** Scikit-learn (`RandomForestClassifier`), Pandas, NumPy, Joblib
- **Deployment:** Vercel (`frontend/`), Render (`backend/`), Neon PostgreSQL

---

## Key Features (18 Complete Frontend Pages)

1. Landing Page (`/`)
2. Farmer Registration (`/register`)
3. Farmer Login (`/login`)
4. Admin Login (`/admin/login`)
5. Farmer Dashboard (`/dashboard`)
6. Farmer Profile (`/profile`)
7. Farm Details Management (`/farms`)
8. AI Crop Recommendations (`/recommendations`) — Top 5 ranked with explanations
9. Market Intelligence (`/market-intelligence`)
10. Crop Price Trends (`/price-trends`) — 12-month & seasonal & cross-market charts
11. Crop Demand & Supply Analysis (`/demand-supply`)
12. Profit Calculator (`/profit-calculator`) — Save to DB + crop comparison
13. Market Risk Analysis (`/risk-analysis`) — Low / Medium / High + alternatives
14. Recommendation History (`/history`)
15. Admin Dashboard (`/admin`)
16. Crop Management CRUD (`/admin/crops`)
17. Market Data Management (`/admin/market-data`)
18. Dataset Upload / CSV Import (`/admin/datasets`)

---

## Quick Start on Windows (VS Code)

See [LOCAL_SETUP.md](./LOCAL_SETUP.md) for full step-by-step instructions.

### Option A: Automated Scripts
1. Extract `FasalIQ_Complete_Project.zip` and open the `FasalIQ` folder in VS Code.
2. Double-click **`setup.bat`** (creates venv, installs dependencies, trains ML model, seeds DB).
3. Double-click **`start_backend.bat`** → API runs at `http://localhost:8000` (Swagger docs: `http://localhost:8000/docs`).
4. Double-click **`start_frontend.bat`** → Frontend runs at `http://localhost:5173`.

### Option B: VS Code Terminals

**Terminal 1 (Backend):**
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m app.ml.train_model
python -m app.database.init_db
python -m app.database.seed
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 (Frontend):**
```powershell
cd frontend
copy .env.example .env
npm install
npm run dev
```

---

## Default Seed Accounts (Placeholder Dev Credentials)

Created automatically when running `python -m app.database.seed` (configured in `backend/.env`):

- **Admin:** `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` (default template in `.env.example`: `admin@fasaliq.com` / `ChangeMeAdmin@123`)
- **Farmer:** `SEED_FARMER_EMAIL` / `SEED_FARMER_PASSWORD` (default template in `.env.example`: `farmer@fasaliq.com` / `ChangeMeFarmer@123`)

> Always change these placeholders in production and never commit `.env` to GitHub.

---

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for complete **Neon PostgreSQL + Render Backend + Vercel Frontend** deployment steps.

## Documentation

- [LOCAL_SETUP.md](./LOCAL_SETUP.md)
- [DEPLOYMENT.md](./DEPLOYMENT.md)
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)
- [docs/DATABASE_SCHEMA.md](./docs/DATABASE_SCHEMA.md)
- [docs/API_REFERENCE.md](./docs/API_REFERENCE.md)
- [backend/datasets/README_DATASETS.md](./backend/datasets/README_DATASETS.md)
