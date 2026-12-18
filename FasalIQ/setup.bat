@echo off
title FasalIQ - First-Time Setup
echo ============================================================
echo   FasalIQ - Automated Windows Setup
echo ============================================================
echo.

REM 1. Backend virtual environment & dependencies
cd /d "%~dp0backend"
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [OK] Created backend\.env from .env.example (please review DATABASE_URL and SECRET_KEY).
)
if not exist ".venv" (
    echo [INFO] Creating Python virtual environment in backend\.venv...
    python -m venv .venv
)
echo [INFO] Installing backend Python dependencies...
call ".venv\Scripts\activate.bat"
python -m pip install --upgrade pip
pip install -r requirements.txt

echo [INFO] Training ML crop suitability model (sample agronomic data)...
python -m app.ml.train_model

echo [INFO] Initializing database schema and seeding SAMPLE_DEMO_DATA...
python -m app.database.init_db
python -m app.database.seed

REM 2. Frontend dependencies
cd /d "%~dp0frontend"
if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [OK] Created frontend\.env from .env.example.
)
echo [INFO] Installing frontend npm dependencies...
call npm.cmd install

echo.
echo ============================================================
echo   Setup Complete!
echo   - Start backend : double-click start_backend.bat
echo   - Start frontend: double-click start_frontend.bat
echo ============================================================
pause
