@echo off
REM WSL Setup Launcher for Windows
REM This script launches the WSL setup from Windows

echo ==================================================
echo   Duplicate Detector - WSL Setup Launcher
echo ==================================================
echo.

REM Check if WSL is installed
wsl --list --verbose >nul 2>&1
if errorlevel 1 (
    echo ERROR: WSL not installed or not working
    echo.
    echo Please install WSL first:
    echo   1. Open PowerShell as Administrator
    echo   2. Run: wsl --install
    echo   3. Restart computer
    echo   4. Run this script again
    pause
    exit /b 1
)

echo WSL is installed
echo.

REM Get current directory
set "SCRIPT_DIR=%~dp0"
set "PROJECT_DIR=%SCRIPT_DIR%.."

echo Launching WSL setup script...
echo.
echo This will:
echo   1. Set up Python virtual environment in WSL
echo   2. Install all project dependencies
echo   3. Run validation tests
echo   4. Verify duplicate detection works
echo.
pause

REM Convert Windows path to WSL path
set "WSL_PATH=/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/MyScripts/Scripts.DupDetector"

REM Launch WSL setup script
wsl bash -c "cd '%WSL_PATH%' && chmod +x scripts/setup_wsl.sh && scripts/setup_wsl.sh"

echo.
echo ==================================================
echo   Setup Complete!
echo ==================================================
echo.
echo To use the project in WSL:
echo   1. Open WSL: wsl
echo   2. Navigate: cd "%WSL_PATH%"
echo   3. Activate environment: source .venv_wsl/bin/activate
echo   4. Run scan: python3 dup-detector.py scan --root /home --benchmark
echo.
pause
