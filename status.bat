@echo off
REM View login status and configuration.
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
chcp 65001 >nul 2>nul

python pf.py status

echo.
pause
