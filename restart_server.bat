@echo off
REM Restart server with cache clearing - prevents stale code issues
echo ==============================================
echo  STH ERP - Restart Server (Cache Clear)
echo ==============================================

REM 1) Kill any running Python/Uvicorn processes on port 8000
echo Stopping existing server...
FOR /F "tokens=5" %%P IN ('netstat -ano ^| find ":8000" ^| find "LISTENING"') DO (
    taskkill /F /PID %%P >nul 2>&1
    echo [OK] Stopped process %%P
)
timeout /t 2 /nobreak >nul

REM 2) Clear Python cache files
echo Clearing Python cache...
powershell -Command "Get-ChildItem -Recurse -Include *.pyc | Remove-Item -Force -ErrorAction SilentlyContinue"
powershell -Command "Get-ChildItem -Recurse -Directory -Filter '__pycache__' | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue"
echo [OK] Cache cleared.

REM 3) Start server with reload
echo Starting server with auto-reload...
SET PYTHONIOENCODING=utf-8
cd /d "%~dp0"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause

