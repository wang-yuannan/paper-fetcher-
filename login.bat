@echo off
REM Login to Inner Mongolia University (opens an Edge window).
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
chcp 65001 >nul 2>nul

python pf.py login %*

echo.
pause
