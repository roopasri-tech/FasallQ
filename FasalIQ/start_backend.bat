@echo off
title FasalIQ Backend (FastAPI - Port 8000)
cd /d "%~dp0backend"

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [INFO] Created backend\.env from .env.example
)

if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
) else (
    echo [WARN] No virtual environment found at backend\.venv. Using system Python.
)

echo [INFO] Ensuring database schema and initial sample data exist...
python -m app.database.init_db
python -m app.database.seed

echo.
echo [START] FasalIQ API running at http://localhost:8000
echo [DOCS]  Swagger UI at http://localhost:8000/docs
echo.
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause
