@echo off
title QC Central - Starting...
echo ============================================
echo  QC Central  ^|  Ipsos
echo ============================================
echo.
cd /d "%~dp0"

REM ── Load .env first so DATABASE_URL can be set there ─────────────────
if exist ".env" (
    for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
        if not "%%A"=="" if not "%%A:~0,1%"=="#" set "%%A=%%B"
    )
)

REM ── Decide database mode ─────────────────────────────────────────────
if "%DATABASE_URL%"=="" (
    echo [1/2] Database: SQLite  ^(qc_dashboard.db^)
    goto :start_app
)

echo [1/3] Database: SQL Server  ^(%DATABASE_URL%^)

REM ── Ensure SQL Server service is running (only needed for MSSQL) ──────
sc query MSSQLSERVER | find "RUNNING" >nul 2>&1
if errorlevel 1 (
    echo       Starting SQL Server service...
    net start MSSQLSERVER
    if errorlevel 1 (
        echo.
        echo  ERROR: Could not start SQL Server.
        echo  Make sure SQL Server is installed and you are running
        echo  this as Administrator.
        echo.
        pause
        exit /b 1
    )
    echo       Waiting for SQL Server to be ready...
    timeout /t 8 /nobreak >nul
    echo       SQL Server started OK.
) else (
    echo       SQL Server is already running.
)

REM ── Start application ─────────────────────────────────────────────────
:start_app
echo [2/2] Starting QC Central...
echo.
echo  API will be available at: http://localhost:8000
echo  Press Ctrl+C to stop.
echo.
python start.py
pause
