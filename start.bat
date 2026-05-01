@echo off
REM Boot Jarvis web portal (chat UI in browser).
REM Voice version is still available via:  python jarvis\main.py
REM Usage:  start.bat   (or double-click)

setlocal
cd /d "%~dp0"

echo.
echo   =================================================
echo                    J A R V I S
echo                web portal . starting
echo   =================================================
echo.

if not exist "jarvis\.env" (
    echo   ERROR: jarvis\.env is missing.
    echo   Run: copy jarvis\.env.example jarvis\.env   and fill in your keys.
    exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
    echo   ERROR: 'python' is not on PATH.
    exit /b 1
)

python jarvis\web\server.py
endlocal
