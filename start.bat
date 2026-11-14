@echo off
echo ========================================================
echo   Launching Crypto Futures Analyzer ^& Terminal Engine
echo ========================================================

:: 1. Launch FastAPI Backend on port 8001
start "Crypto Futures Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && ..\venv\Scripts\uvicorn main:app --reload --port 8001"

:: 2. Wait for backend to initialize
timeout /t 2 /nobreak >nul

:: 3. Launch Vite React Frontend in a separate window
start "Crypto Futures Frontend (Vite React)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

:: 4. Wait for Vite server to boot up
timeout /t 3 /nobreak >nul

:: 5. Auto-launch Google Chrome directly to the trading terminal
start chrome "http://localhost:5173" || start "" "http://localhost:5173"

echo.
echo [OK] Backend running on:  http://127.0.0.1:8001
echo [OK] Frontend running on: http://localhost:5173
echo [OK] Chrome browser launched!
echo.
