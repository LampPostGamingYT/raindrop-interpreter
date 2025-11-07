@echo off
REM Launcher for Raindrop .drop files
REM This script is called when a .drop file is double-clicked

REM Get the full path of the .drop file that was double-clicked
set "DROP_FILE=%~1"

REM Get the directory where this batch file is located
set "SCRIPT_DIR=%~dp0"

REM Run the Python interpreter with the .drop file
python "%SCRIPT_DIR%raindrop.py" "%DROP_FILE%"

REM Keep the window open if there was an error
if errorlevel 1 (
    echo.
    echo Press any key to exit...
    pause >nul
)

