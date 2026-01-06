@echo off
REM STH ERP - Test Runner Script for Windows
REM Provides easy test execution with various options

echo.
echo ========================================
echo   STH ERP - Automated Test Suite
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [WARNING] Virtual environment not found
    echo Please run: python -m venv venv
    echo.
)

REM Check if pytest is installed
python -c "import pytest" 2>nul
if errorlevel 1 (
    echo [ERROR] pytest not found
    echo Installing test dependencies...
    pip install -r tests\requirements-test.txt
    echo.
)

REM Parse command line arguments
if "%1"=="" goto :menu
if /i "%1"=="all" goto :all_tests
if /i "%1"=="smoke" goto :smoke_tests
if /i "%1"=="regression" goto :regression_tests
if /i "%1"=="validation" goto :validation_tests
if /i "%1"=="dashboard" goto :dashboard_tests
if /i "%1"=="coverage" goto :coverage_tests
if /i "%1"=="parallel" goto :parallel_tests
if /i "%1"=="report" goto :html_report
goto :menu

:menu
echo Select test suite to run:
echo.
echo  1. All Tests
echo  2. Smoke Tests (Quick)
echo  3. Regression Tests
echo  4. Validation Tests
echo  5. Dashboard Tests
echo  6. All Tests with HTML Report
echo  7. Coverage Report
echo  8. Parallel Execution
echo  9. Exit
echo.
set /p choice="Enter choice (1-9): "

if "%choice%"=="1" goto :all_tests
if "%choice%"=="2" goto :smoke_tests
if "%choice%"=="3" goto :regression_tests
if "%choice%"=="4" goto :validation_tests
if "%choice%"=="5" goto :dashboard_tests
if "%choice%"=="6" goto :html_report
if "%choice%"=="7" goto :coverage_tests
if "%choice%"=="8" goto :parallel_tests
if "%choice%"=="9" goto :end
goto :menu

:all_tests
echo.
echo Running all tests...
pytest -v
goto :end

:smoke_tests
echo.
echo Running smoke tests (quick validation)...
pytest -m smoke -v
goto :end

:regression_tests
echo.
echo Running regression test suite...
pytest -m regression -v
goto :end

:validation_tests
echo.
echo Running validation tests...
pytest -m validation -v
goto :end

:dashboard_tests
echo.
echo Running dashboard tests...
pytest -m dashboard -v
goto :end

:html_report
echo.
echo Running all tests with HTML report...
pytest -v --html=test_report.html --self-contained-html
echo.
echo Report generated: test_report.html
echo Opening in browser...
start test_report.html
goto :end

:coverage_tests
echo.
echo Running tests with coverage report...
pytest --cov=src --cov-report=html --cov-report=term -v
echo.
echo Coverage report generated in: htmlcov\index.html
echo Opening in browser...
start htmlcov\index.html
goto :end

:parallel_tests
echo.
echo Running tests in parallel...
pytest -n auto -v
goto :end

:end
echo.
echo Test execution complete!
echo.
pause











