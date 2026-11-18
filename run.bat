@echo off
setlocal enabledelayedexpansion
title QC Central - Starting...
echo ============================================
echo  QC Central  ^|  Ipsos
echo ============================================
echo.
cd /d "%~dp0"

REM ── Load .env first so DATABASE_URL can be set there ─────────────────
if exist ".env" (
    for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
        set "_key=%%A"
        if not "!_key!"=="" if not "!_key:~0,1!"=="#" set "%%A=%%B"
    )
)

REM ── Check Python is available ─────────────────────────────────────────
set PYTHON_CMD=
where python >nul 2>&1 && set PYTHON_CMD=python
if "%PYTHON_CMD%"=="" (
    where py >nul 2>&1 && set PYTHON_CMD=py
)
if "%PYTHON_CMD%"=="" (
    echo.
    echo  ERROR: Python not found.
    echo  Please install Python 3.11+ from https://python.org
    echo  and make sure to check "Add Python to PATH" during install.
    echo.
    pause
    exit /b 1
)
echo  Python found: %PYTHON_CMD%

REM ── Check dependencies are installed ─────────────────────────────────
%PYTHON_CMD% -c "import fastapi, uvicorn" >nul 2>&1
if errorlevel 1 (
    echo.
    echo  Installing dependencies...
    %PYTHON_CMD% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo  ERROR: Failed to install dependencies.
        echo  Try running:  pip install -r requirements.txt
        echo.
        pause
        exit /b 1
    )
)

REM ── Start application ─────────────────────────────────────────────────
echo [1/1] Database: SQLite  ^(qc_dashboard.db^)
echo [2/2] Starting QC Central...
echo.
echo  API will be available at: http://localhost:8000
echo  Open your browser to: http://localhost:8000
echo  Press Ctrl+C to stop.
echo.
%PYTHON_CMD% start.py
if errorlevel 1 (
    echo.
    echo  ERROR: Application crashed. See error above.
)
echo.
pause
