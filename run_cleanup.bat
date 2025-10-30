@echo off
REM Daily PDF Cleanup Script for Windows Task Scheduler
REM This script runs the PDF cleanup to delete files older than 24 hours

cd /d "%~dp0"
python cleanup_old_pdfs.py --hours 24

REM Exit with the same code as the Python script
exit /b %ERRORLEVEL%
