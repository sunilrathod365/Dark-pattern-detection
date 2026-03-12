@echo off
echo ========================================
echo Starting Dark Pattern Detection Backend
echo ========================================
echo.

cd /d "%~dp0"

echo Current directory: %cd%
echo.

REM Check if venv exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo WARNING: Virtual environment not found at venv\
    echo Trying to run with system Python...
)

echo.
echo Starting FastAPI server on http://localhost:8000
echo Press Ctrl+C to stop the server
echo.
echo API Documentation:
echo   - Swagger UI: http://localhost:8000/docs
echo   - ReDoc: http://localhost:8000/redoc
echo.

REM Try full server first, fallback to demo
echo Attempting to start full server...
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level info
if errorlevel 1 (
    echo.
    echo ========================================
    echo Full server failed. Starting demo server...
    echo ========================================
    echo.
    python demo_server.py
)

pause
