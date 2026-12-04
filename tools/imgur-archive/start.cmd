@echo off
where py >nul 2>&1
if errorlevel 1 (
    echo Python 3 is required. Install it from python.org with Tcl/Tk enabled.
    pause
    exit /b 1
)
py -3 "%~dp0app.py"
if errorlevel 1 pause
