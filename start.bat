@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
rem Safe default: no auto-publish, gray mode read-only (same as .env.example).
rem To publish, change these two lines or .env explicitly.
set "ENABLE_XHS_PUBLISH=false"
set "XHS_GRAY_MODE=readonly"
rem Versioned URL: http://127.0.0.1:8765/?v=20261106-v5
set "APP_URL=http://127.0.0.1:8765/?v=20261106-v5"
title Jichuang - Personal XHS Operations Agent

set "PS=powershell"
where pwsh >nul 2>nul
if not errorlevel 1 set "PS=pwsh"

rem If an instance is already healthy, reuse it. scripts\check_port.ps1 validates it.
netstat -ano | findstr /R /C:":8765 .*LISTENING" >nul 2>nul
if not errorlevel 1 (
    "%PS%" -NoProfile -ExecutionPolicy Bypass -File "scripts\check_port.ps1" -Port 8765
    if not errorlevel 1 (
        echo Opening existing instance: %APP_URL%
        if not "%JICHUANG_NO_BROWSER%"=="1" start "" "%APP_URL%"
        exit /b 0
    )
)

echo Starting Jichuang...
echo URL: %APP_URL%
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "scripts\start.ps1"
set "CODE=%ERRORLEVEL%"
if not "%CODE%"=="0" (
    echo.
    echo [ERROR] Startup failed. Exit code %CODE%.
    echo         See the messages above.
    pause
)
exit /b %CODE%
