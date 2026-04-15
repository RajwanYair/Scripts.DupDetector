@echo off
REM Enhanced Duplicate File Finder - WSL Deployment Script for Intel Corporate Environment
REM This script deploys the project from Windows to WSL with Intel proxy configuration

echo.
echo ================================================================
echo  Enhanced Duplicate File Finder - Intel WSL Deployment
echo ================================================================
echo  Deploying to WSL with Intel corporate proxy configuration...
echo ================================================================
echo.

REM Check if WSL is available
wsl --list --quiet >nul 2>&1
if errorlevel 1 (
    echo ERROR: WSL is not available or not installed
    echo Please install WSL and try again
    pause
    exit /b 1
)

REM Get current directory
set "PROJECT_DIR=%~dp0.."
echo Current Windows project directory: %PROJECT_DIR%
echo.

REM Check if deployment script exists
if not exist "%PROJECT_DIR%\scripts\deploy_wsl_intel.sh" (
    echo ERROR: WSL deployment script not found
    echo Expected: %PROJECT_DIR%\scripts\deploy_wsl_intel.sh
    pause
    exit /b 1
)

echo ✅ Found WSL deployment script
echo.

REM Make sure the script is executable and copy it to WSL
echo 📁 Preparing WSL deployment...
wsl chmod +x "%PROJECT_DIR%\scripts\deploy_wsl_intel.sh"

REM Run the deployment script in WSL
echo 🚀 Starting WSL deployment with Intel proxy configuration...
echo.
wsl bash "%PROJECT_DIR%\scripts\deploy_wsl_intel.sh" --configure-proxy --install-deps --test

if errorlevel 1 (
    echo.
    echo ❌ WSL deployment encountered some issues
    echo Check the output above for details
    echo.
) else (
    echo.
    echo ✅ WSL deployment completed successfully!
    echo.
)

echo ================================================================
echo  Post-Deployment Information
echo ================================================================
echo.
echo WSL Project Location: ~/duplicate-finder-enterprise
echo Quick Start Command:  wsl cd ~/duplicate-finder-enterprise ^&^& ./start_dupfinder_wsl.sh --help
echo Intel Configuration: config/config_intel.yaml
echo.
echo Examples:
echo   wsl ~/duplicate-finder-enterprise/examples/intel/scan_home_directory.sh
echo   wsl ~/duplicate-finder-enterprise/examples/intel/scan_specific_folder.sh /mnt/c/Users/%USERNAME%/Documents
echo.
echo Enterprise Features:
echo   - Intel corporate proxy configured automatically
echo   - User-space security model enabled
echo   - Error resilience with continuation logic
echo   - Fast execution optimized for corporate network
echo   - Comprehensive reporting and validation
echo.

REM Offer to start WSL session
echo ================================================================
set /p "start_wsl=Start WSL session in project directory? (y/n): "
if /i "%start_wsl%"=="y" (
    echo Starting WSL session...
    wsl -d Ubuntu-Preview bash -c "cd ~/duplicate-finder-enterprise && bash"
) else (
    echo.
    echo To start working with the project:
    echo   wsl -d Ubuntu-Preview
    echo   cd ~/duplicate-finder-enterprise
    echo   ./start_dupfinder_wsl.sh --help
)

echo.
echo Press any key to exit...
pause >nul
