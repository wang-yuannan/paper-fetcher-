@echo off
REM Fetch a paper. Drag a DOI onto this file, or:  fetch.bat 10.1038/xxxx
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
chcp 65001 >nul 2>nul

if "%~1"=="" (
    echo.
    echo   paper-fetcher
    echo   ------------------------------------------------------------
    echo   Drag a DOI onto this file, or run:
    echo       fetch.bat 10.1038/nature14539
    echo       fetch.bat 1706.03762
    echo.
    echo   Other commands:  status.bat   login.bat
    echo   ------------------------------------------------------------
    echo.
    python pf.py status
    echo.
    pause
    exit /b 0
)

python pf.py fetch %*

echo.
echo   ------------------------------------------------------------
echo   PDF folder: %USERPROFILE%\.paper-fetcher\papers
echo   ------------------------------------------------------------
echo.
pause
