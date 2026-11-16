@echo off
title QC Central - Starting...
echo ============================================
echo  QC Central  ^|  Ipsos
echo ============================================
echo.
cd /d "%~dp0"

REM ── 1. Ensure SQL Server service is running ──────────────────────────
echo [1/3] Checking SQL Server...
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

REM ── 2. Set environment ───────────────────────────────────────────────
echo [2/3] Configuring environment...

REM  DATABASE_URL tells the app to use SQL Server instead of SQLite.
REM  Edit the SA password below to match your SQL Server SA password.
set DATABASE_URL=mssql://SA:Ipsos@QC2026!@localhost,1433/qc_dashboard

REM  Load any extra settings from .env if present
if exist ".env" (
    for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
        if not "%%A"=="" if not "%%A:~0,1%"=="#" set "%%A=%%B"
    )
)

REM ── 3. Start application ─────────────────────────────────────────────
echo [3/3] Starting QC Central...
echo.
echo  API will be available at: http://localhost:8000
echo  Press Ctrl+C to stop.
echo.
python start.py
pause
