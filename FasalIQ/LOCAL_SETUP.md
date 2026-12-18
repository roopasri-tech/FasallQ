# Local Setup Guide (Windows 10 / 11 + VS Code)

## 1. Required Software

Install these before running FasalIQ locally:

1. **Python 3.11 or 3.12+** (check "Add Python to PATH" during installation)
2. **Node.js 18+ or 20 LTS** (includes `npm`)
3. **Visual Studio Code**
4. **Git** (for pushing to GitHub)
5. **PostgreSQL 15+** *(Optional for local development — you can also use free Neon PostgreSQL or the default SQLite fallback in `.env.example`)*

Verify installations in PowerShell:
```powershell
python --version
node --version
npm --version
git --version
```

> **Windows PowerShell note:** If `npm` fails with an execution policy error, use `npm.cmd` instead of `npm` (or run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`).

---

## 2. Backend Setup

```powershell
cd FasalIQ\backend
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`:
- Generate a strong `SECRET_KEY`:
  ```powershell
  python -c "import secrets; print(secrets.token_urlsafe(48))"
  ```
- Set `DATABASE_URL`:
  - **Quick local SQLite demo:** keep `sqlite:///./fasaliq_local.db`
  - **Local PostgreSQL:** `postgresql://postgres:YOUR_PASSWORD@localhost:5432/fasaliq_db`
  - **Neon PostgreSQL:** paste your Neon connection string ending in `?sslmode=require`

Train the ML model, initialize/migrate database, and seed sample data:
```powershell
python -m app.ml.train_model
# If using PostgreSQL (recommended):
alembic upgrade head
# Or universal SQLAlchemy schema init:
python -m app.database.init_db
python -m app.database.seed
```

Start the FastAPI backend:
```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- API root: `http://localhost:8000`
- Health check: `http://localhost:8000/api/health`
- Interactive Swagger docs: `http://localhost:8000/docs`

---

## 3. Frontend Setup

Open a second terminal in VS Code:
```powershell
cd FasalIQ\frontend
copy .env.example .env
npm install
npm run dev
```
Ensure `frontend/.env` contains:
```env
VITE_API_BASE_URL=http://localhost:8000/api
```
Open **`http://localhost:5173`** in your browser.

---

## 4. Running Automated Tests

From `backend/` (with `.venv` activated):
```powershell
pytest -v
```
Tests run against an isolated in-memory SQLite database and cover registration, login, profile & farm CRUD, crops, markets, AI recommendations, profit calculations, risk analysis, RBAC admin protection, and CSV uploads.
