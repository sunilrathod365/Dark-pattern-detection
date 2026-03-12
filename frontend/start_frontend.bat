@echo off
echo ========================================
echo Starting Dark Pattern Detection Frontend
echo ========================================
echo.

cd /d "%~dp0"

echo Starting Next.js development server...
echo.
echo Frontend will be available at:
echo   http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

call npm run dev
