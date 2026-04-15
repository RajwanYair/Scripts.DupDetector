@echo off
REM Windows Installation Script for Duplicate File Finder
REM Automatically installs all dependencies and sets up the environment

echo ==========================================
echo Duplicate File Finder - Windows Installer
echo ==========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    echo After installation, restart this script.
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Run setup and dependency check
echo Step 1: Checking dependencies...
python setup.py --detailed
if %errorlevel% neq 0 (
    echo ERROR: Dependency check failed
    pause
    exit /b 1
)
echo.

REM Install missing dependencies
echo Step 2: Installing dependencies...
python setup.py --install
if %errorlevel% neq 0 (
    echo WARNING: Some dependencies could not be installed automatically
    echo You may need to install them manually using pip
)
echo.

REM Install recommended packages
echo Step 3: Installing recommended packages...
python -m pip install rich blake3 send2trash requests imagehash
echo.

REM Run tests
echo Step 4: Running tests...
python setup.py --test --platform windows
if %errorlevel% neq 0 (
    echo WARNING: Some tests failed, but the application may still work
)
echo.

REM Create desktop shortcut (optional)
echo Step 5: Would you like to create a desktop shortcut? (y/n)
set /p create_shortcut=
if /i "%create_shortcut%"=="y" (
    echo Creating desktop shortcut...
    set "shortcut_path=%USERPROFILE%\Desktop\Duplicate Finder.lnk"
    set "target_path=%CD%\duplicate_finder.py"
    set "work_dir=%CD%"
    
    powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%shortcut_path%'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '%target_path%'; $Shortcut.WorkingDirectory = '%work_dir%'; $Shortcut.Save()"
    echo Desktop shortcut created.
)
echo.

echo ==========================================
echo Installation Complete!
echo ==========================================
echo.
echo You can now use the Duplicate File Finder:
echo.
echo Basic usage:
echo   python duplicate_finder.py --help
echo.
echo Scan a directory:
echo   python duplicate_finder.py --root "C:\Users\%USERNAME%\Documents" --dry-run
echo.
echo Interactive mode:
echo   python duplicate_finder.py --interactive --config config\config.yaml
echo.
echo For more information, see docs\README.md
echo.
pause
