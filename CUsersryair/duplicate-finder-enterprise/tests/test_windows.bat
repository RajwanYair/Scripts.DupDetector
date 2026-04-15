@echo off
REM Windows Test Script for Duplicate Finder
REM This script tests the duplicate finder on Windows systems

echo ==========================================
echo Windows Duplicate Finder Test Suite
echo ==========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://python.org
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Run setup and dependency check
echo Step 1: Running dependency check...
python setup.py --platform windows
if %errorlevel% neq 0 (
    echo ERROR: Dependency check failed
    pause
    exit /b 1
)
echo.

REM Create test data
echo Step 2: Creating test data...
mkdir test_data 2>nul
echo This is test content for duplicate detection. > test_data\file1.txt
echo This is test content for duplicate detection. > test_data\file1_copy.txt
echo Different content for testing purposes. > test_data\file2.txt
mkdir test_data\subdir 2>nul
echo This is test content for duplicate detection. > test_data\subdir\file3.txt
echo Unique content that should not be flagged. > test_data\subdir\file4.txt

REM Create binary test files
fsutil file createnew test_data\binary_file.bin 4000 2>nul
copy test_data\binary_file.bin test_data\binary_file_copy.bin >nul
echo Test data created successfully.
echo.

REM Test 1: Basic duplicate detection with dry-run
echo Step 3: Testing basic duplicate detection (dry-run)...
python dup_finder_enhanced.py --config config.yaml --root test_data --dry-run --verbose
if %errorlevel% neq 0 (
    echo ERROR: Basic duplicate detection test failed
    goto cleanup
)
echo.

REM Test 2: Interactive mode simulation (will skip actual interaction)
echo Step 4: Testing configuration loading...
python -c "from enhanced_config import ConfigManager; cm = ConfigManager('config.yaml'); print('Config loaded successfully'); print(f'Root dir: {cm.get(\"scan.root_directory\")}')"
if %errorlevel% neq 0 (
    echo ERROR: Configuration test failed
    goto cleanup
)
echo.

REM Test 3: Cache functionality
echo Step 5: Testing cache functionality...
python -c "from enhanced_core import CacheManager; cm = CacheManager({'enabled': True, 'database_file': 'test_cache.db'}); print('Cache manager initialized'); print(cm.get_cache_stats())"
if %errorlevel% neq 0 (
    echo ERROR: Cache test failed
    goto cleanup
)
echo.

REM Test 4: Hash manager
echo Step 6: Testing hash manager...
python -c "from enhanced_core import HashManager; hm = HashManager({'algorithm': 'sha256'}); print('Hash manager initialized'); print(f'Test hash: {hm.hash_data(b\"test data\")}')"
if %errorlevel% neq 0 (
    echo ERROR: Hash manager test failed
    goto cleanup
)
echo.

REM Test 5: Report generation
echo Step 7: Testing report generation...
if exist duplicates_report.json (
    echo JSON report found, checking content...
    python -c "import json; data = json.load(open('duplicates_report.json')); print(f'Report contains {len(data.get(\"duplicate_groups\", {}))} group types')"
)
echo.

REM Test 6: Memory and performance check
echo Step 8: Testing performance monitoring...
python -c "import psutil; print(f'Available memory: {psutil.virtual_memory().available / (1024*1024*1024):.1f} GB'); print(f'CPU count: {psutil.cpu_count()}')"
echo.

REM Test WSL detection if available
echo Step 9: Checking WSL availability...
wsl --version >nul 2>&1
if %errorlevel% equ 0 (
    echo WSL is available, testing Linux compatibility...
    wsl python3 setup.py --platform linux --test
    if %errorlevel% equ 0 (
        echo WSL test passed
    ) else (
        echo WSL test failed - this is not critical for Windows testing
    )
) else (
    echo WSL not available - skipping cross-platform test
)
echo.

echo ==========================================
echo All Windows tests completed successfully!
echo ==========================================
echo.
echo Next steps:
echo 1. Review the generated reports
echo 2. Test with your actual data directories
echo 3. Customize config.yaml for your needs
echo.

:cleanup
echo Cleaning up test data...
if exist test_data rmdir /s /q test_data
if exist test_cache.db del test_cache.db
if exist .dup_cache.db del .dup_cache.db
if exist duplicates_report.json del duplicates_report.json
if exist duplicates_report.csv del duplicates_report.csv
if exist duplicates_report.html del duplicates_report.html

echo Test cleanup complete.
pause
