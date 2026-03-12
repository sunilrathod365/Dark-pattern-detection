@echo off
echo ========================================
echo Dark Pattern Detection - Backend Setup
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [2/4] Installing Python dependencies...
echo This may take 5-10 minutes on first run...
pip install -r requirements.txt

echo.
echo [3/4] Installing Playwright browsers...
playwright install chromium

echo.
echo [4/4] Creating .env file...
if not exist .env (
    copy .env.example .env
    echo .env file created from .env.example
) else (
    echo .env file already exists
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the backend server, run:
echo   start_backend.bat
echo.
pause
