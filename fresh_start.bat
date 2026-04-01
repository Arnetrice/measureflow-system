@echo off
echo ==============================================
echo  STH ERP - Fresh Start Script
echo ==============================================

REM 1) Kill any running Python/Uvicorn processes
echo Killing old Python/Uvicorn processes...
FOR /F "tokens=5" %%P IN ('netstat -ano ^| find ":8000" ^| find "LISTENING"') DO taskkill /F /PID %%P >nul 2>&1
tasklist | find "python" >nul
IF %ERRORLEVEL%==0 (
    taskkill /F /IM python.exe >nul 2>&1
    echo [OK] Python processes terminated.
) ELSE (
    echo [INFO] No running Python processes found.
)

REM 2) Purge all .pyc files and __pycache__ folders
echo Purging .pyc files and __pycache__ folders...
powershell -Command "Get-ChildItem -Recurse -Include *.pyc | Remove-Item -Force"
powershell -Command "Get-ChildItem -Recurse -Directory -Filter '__pycache__' | Remove-Item -Recurse -Force"
echo [OK] Purge complete.

REM 3) Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM 4) Start uvicorn with reload enabled
echo Starting server with reload enabled...
uvicorn main:app --reload --host 0.0.0.0 --port 8000

pause

