@echo off
REM Image Encryption Tool - Startup Script
REM For starting the development server

setlocal enabledelayedexpansion

REM Get script directory
set "SCRIPT_DIR=%~dp0"
set "PROJECT_ROOT=%SCRIPT_DIR%"
set "BACKEND_DIR=%PROJECT_ROOT%backend"

echo ========================================
echo Image Encryption Tool - Dev Server
echo ========================================
echo Project Root: %PROJECT_ROOT%
echo Backend Dir: %BACKEND_DIR%
echo ========================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Python detected: %PYTHON_VERSION%
echo.

REM Check and install dependencies
echo Checking dependencies...
set "REQUIREMENTS_FILE=%PROJECT_ROOT%requirements.txt"

if exist "%REQUIREMENTS_FILE%" (
    echo Installing dependencies...
    python -m pip install -r "%REQUIREMENTS_FILE%" --quiet
    if %errorlevel% equ 0 (
        echo Dependencies installed successfully.
    ) else (
        echo WARNING: Dependency installation may have issues, attempting to start server...
    )
) else (
    echo WARNING: requirements.txt not found.
)
echo.

REM Change to backend directory
cd /d "%BACKEND_DIR%"
if %errorlevel% neq 0 (
    echo ERROR: Cannot access backend directory: %BACKEND_DIR%
    pause
    exit /b 1
)

REM Start the server
echo ========================================
echo Starting server...
echo Server URL: http://127.0.0.1:8000
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Server startup failed with exit code %errorlevel%
    pause
    exit /b 1
)

endlocal