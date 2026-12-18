@echo off
title FasalIQ Frontend (Vite - Port 5173)
cd /d "%~dp0frontend"

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [INFO] Created frontend\.env from .env.example
)

if not exist "node_modules" (
    echo [INFO] Installing npm dependencies...
    call npm.cmd install
)

echo.
echo [START] FasalIQ Frontend running at http://localhost:5173
echo.
call npm.cmd run dev
pause
