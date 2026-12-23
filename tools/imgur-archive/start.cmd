@echo off
cd /d "%~dp0..\.."
where pwsh >nul 2>&1
if not errorlevel 1 if exist "%~dp0..\..\scripts\environment.ps1" pwsh -NoProfile -Command ". ./scripts/environment.ps1; if (!(Test-JarvisEnvironment base)) { exit 1 }"
if not errorlevel 1 (
    pwsh -NoProfile -File "%~dp0..\..\scripts\run.ps1" base tools/imgur-archive/app.py
    if not errorlevel 1 exit /b 0
    echo Check scripts/setup.ps1 -Group base and Tk support.
    pause
    exit /b 1
)
where py >nul 2>&1
if errorlevel 1 (
    echo Python 3 is required. Install it from python.org with Tcl/Tk enabled.
    pause
    exit /b 1
)
py -3 "%~dp0app.py"
if errorlevel 1 pause
