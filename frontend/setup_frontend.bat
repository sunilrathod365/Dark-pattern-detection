@echo off
echo ========================================
echo Dark Pattern Detection - Frontend Setup
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Installing Node.js dependencies...
echo This may take 3-5 minutes on first run...
call npm install

echo.
echo [2/2] Creating .env.local file...
if not exist .env.local (
    echo NEXT_PUBLIC_API_URL=http://localhost:8000 > .env.local
    echo .env.local file created
) else (
    echo .env.local file already exists
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the frontend server, run:
echo   start_frontend.bat
echo.
pause
