@echo off
REM Start the FastAPI server with UTF-8 encoding support
SET PYTHONIOENCODING=utf-8
cd /d "%~dp0"
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000



