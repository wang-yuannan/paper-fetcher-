@echo off
REM Diagnose and fix a stuck browser (blank window on second login run).
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
chcp 65001 >nul 2>nul

python pf.py doctor --clean

echo.
echo   ------------------------------------------------------------
echo   If cleanup succeeded, run login.bat again now.
echo   ------------------------------------------------------------
echo.
pause
