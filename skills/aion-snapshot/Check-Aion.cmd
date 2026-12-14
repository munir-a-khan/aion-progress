@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
set "checker=%~dp0scripts\check_once.py"
where python.exe >nul 2>&1
if errorlevel 1 (
    echo Install Python 3.10 or newer and add it to PATH.
    goto done
)
if not exist "%LOCALAPPDATA%\AionProgress\character.local.json" (
    python -B "%checker%" --setup
    if errorlevel 1 goto done
)
echo Checking AION 2 once...
python -B "%checker%" --human
:done
echo.
pause
