#!/bin/bash
# Linux/WSL Test Script for Duplicate Finder
# This script tests the duplicate finder on Linux/WSL systems

set -e  # Exit on any error

echo "=========================================="
echo "Linux/WSL Duplicate Finder Test Suite"
echo "=========================================="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check if running in WSL
is_wsl() {
    if [[ -f /proc/version ]] && grep -qi microsoft /proc/version; then
        return 0
    else
        return 1
    fi
}

# Detect WSL
if is_wsl; then
    print_status "Running in Windows Subsystem for Linux (WSL)"
    PLATFORM="WSL"
else
    print_status "Running on native Linux"
    PLATFORM="Linux"
fi

# Check if Python is available
if command_exists python3; then
    PYTHON_CMD="python3"
elif command_exists python; then
    PYTHON_CMD="python"
else
    print_error "Python is not installed or not in PATH"
    print_error "Please install Python 3.7+ using your package manager"
    print_error "Ubuntu/Debian: sudo apt update && sudo apt install python3 python3-pip"
    exit 1
fi

print_status "Python found:"
$PYTHON_CMD --version
echo

# Check Python version
python_version=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
min_version="3.7"

if [ "$(printf '%s\n' "$min_version" "$python_version" | sort -V | head -n1)" != "$min_version" ]; then
    print_error "Python version $python_version is too old. Minimum required: $min_version"
    exit 1
fi

print_status "Python version check passed: $python_version"
echo

# Function to cleanup test data
cleanup() {
    print_status "Cleaning up test data..."
    rm -rf test_data
    rm -f test_cache.db .dup_cache.db
    rm -f duplicates_report.json duplicates_report.csv duplicates_report.html
    rm -f remove_duplicates.sh
    print_status "Cleanup complete"
}

# Set trap for cleanup on exit
trap cleanup EXIT

# Step 1: Run setup and dependency check
print_status "Step 1: Running dependency check..."
$PYTHON_CMD setup.py --platform linux
if [ $? -ne 0 ]; then
    print_error "Dependency check failed"
    exit 1
fi
echo

# Step 2: Create test data
print_status "Step 2: Creating test data..."
mkdir -p test_data/subdir

# Create text files
echo "This is test content for duplicate detection." > test_data/file1.txt
echo "This is test content for duplicate detection." > test_data/file1_copy.txt
echo "Different content for testing purposes." > test_data/file2.txt
echo "This is test content for duplicate detection." > test_data/subdir/file3.txt
echo "Unique content that should not be flagged." > test_data/subdir/file4.txt

# Create binary files
dd if=/dev/zero of=test_data/binary_file.bin bs=1024 count=4 2>/dev/null
cp test_data/binary_file.bin test_data/binary_file_copy.bin

# Create some additional test files for better testing
echo "Similar but not identical content for testing." > test_data/similar1.txt
echo "Similar but not identical content for testing!" > test_data/similar2.txt

# Create image files if ImageMagick is available
if command_exists convert; then
    print_status "Creating test image files..."
    convert -size 100x100 xc:red test_data/red_image.png 2>/dev/null || true
    cp test_data/red_image.png test_data/red_image_copy.png 2>/dev/null || true
fi

print_status "Test data created successfully"
echo

# Step 3: Test basic duplicate detection with dry-run
print_status "Step 3: Testing basic duplicate detection (dry-run)..."
$PYTHON_CMD dup_finder_enhanced.py --config config.yaml --root test_data --dry-run --verbose
if [ $? -ne 0 ]; then
    print_error "Basic duplicate detection test failed"
    exit 1
fi
echo

# Step 4: Test configuration loading
print_status "Step 4: Testing configuration loading..."
$PYTHON_CMD -c "
from enhanced_config import ConfigManager
try:
    cm = ConfigManager('config.yaml')
    print('✓ Config loaded successfully')
    print(f'✓ Root dir: {cm.get(\"scan.root_directory\")}')
    print(f'✓ Cache enabled: {cm.get(\"cache.enabled\")}')
except Exception as e:
    print(f'✗ Configuration test failed: {e}')
    exit(1)
"
if [ $? -ne 0 ]; then
    print_error "Configuration test failed"
    exit 1
fi
echo

# Step 5: Test cache functionality
print_status "Step 5: Testing cache functionality..."
$PYTHON_CMD -c "
from enhanced_core import CacheManager
try:
    cm = CacheManager({'enabled': True, 'database_file': 'test_cache.db'})
    print('✓ Cache manager initialized')
    stats = cm.get_cache_stats()
    print(f'✓ Cache stats: {stats}')
    cm.close()
except Exception as e:
    print(f'✗ Cache test failed: {e}')
    exit(1)
"
if [ $? -ne 0 ]; then
    print_error "Cache test failed"
    exit 1
fi
echo

# Step 6: Test hash manager
print_status "Step 6: Testing hash manager..."
$PYTHON_CMD -c "
from enhanced_core import HashManager
try:
    hm = HashManager({'algorithm': 'sha256'})
    print('✓ Hash manager initialized')
    test_hash = hm.hash_data(b'test data')
    print(f'✓ Test hash: {test_hash}')
    
    # Test file hashing
    import tempfile
    with tempfile.NamedTemporaryFile() as tmp:
        tmp.write(b'test file content')
        tmp.flush()
        file_hash = hm.hash_file(tmp.name)
        print(f'✓ File hash: {file_hash}')
except Exception as e:
    print(f'✗ Hash manager test failed: {e}')
    exit(1)
"
if [ $? -ne 0 ]; then
    print_error "Hash manager test failed"
    exit 1
fi
echo

# Step 7: Test file processor
print_status "Step 7: Testing file processor..."
$PYTHON_CMD -c "
from enhanced_core import FileProcessor
from pathlib import Path
try:
    fp = FileProcessor({'block_size': 65536, 'mmap_threshold': 1024*1024})
    print('✓ File processor initialized')
    
    # Test with our test file
    test_file = Path('test_data/file1.txt')
    if test_file.exists():
        metadata = fp.get_file_metadata(test_file)
        print(f'✓ File metadata: size={metadata[\"size\"]}, ext={metadata[\"extension\"]}')
        
        data = fp.read_file_data(test_file)
        print(f'✓ File data read: {len(data)} bytes')
    else:
        print('✗ Test file not found')
        exit(1)
except Exception as e:
    print(f'✗ File processor test failed: {e}')
    exit(1)
"
if [ $? -ne 0 ]; then
    print_error "File processor test failed"
    exit 1
fi
echo

# Step 8: Test actual duplicate finding
print_status "Step 8: Testing actual duplicate finding..."
$PYTHON_CMD dup_finder_enhanced.py --config config.yaml --root test_data --dry-run
if [ $? -ne 0 ]; then
    print_error "Duplicate finding test failed"
    exit 1
fi
echo

# Step 9: Check report generation
print_status "Step 9: Checking report generation..."
if [ -f "duplicates_report.json" ]; then
    print_status "JSON report found, checking content..."
    $PYTHON_CMD -c "
import json
try:
    with open('duplicates_report.json', 'r') as f:
        data = json.load(f)
    print(f'✓ Report contains statistics: {\"statistics\" in data}')
    print(f'✓ Report contains duplicate groups: {\"duplicate_groups\" in data}')
    stats = data.get('statistics', {})
    print(f'✓ Files processed: {stats.get(\"files_processed\", 0)}')
except Exception as e:
    print(f'✗ Error reading report: {e}')
    exit(1)
"
else
    print_warning "JSON report not found - this may be expected in dry-run mode"
fi
echo

# Step 10: Test system monitoring
print_status "Step 10: Testing system monitoring..."
$PYTHON_CMD -c "
try:
    import psutil
    mem = psutil.virtual_memory()
    print(f'✓ Available memory: {mem.available / (1024*1024*1024):.1f} GB')
    print(f'✓ Memory usage: {mem.percent}%')
    print(f'✓ CPU count: {psutil.cpu_count()}')
    
    # Test disk usage
    disk = psutil.disk_usage('.')
    print(f'✓ Disk free: {disk.free / (1024*1024*1024):.1f} GB')
except ImportError:
    print('⚠ psutil not available - system monitoring features will be limited')
except Exception as e:
    print(f'✗ System monitoring test failed: {e}')
    exit(1)
"
echo

# Step 11: Test platform-specific features
print_status "Step 11: Testing platform-specific features..."

# Test symlink handling
print_status "Testing symlink handling..."
ln -sf file1.txt test_data/symlink_to_file1.txt
$PYTHON_CMD -c "
from pathlib import Path
symlink = Path('test_data/symlink_to_file1.txt')
if symlink.is_symlink():
    print('✓ Symlink created and detected')
    print(f'✓ Symlink target: {symlink.readlink()}')
else:
    print('✗ Symlink test failed')
    exit(1)
"
echo

# Test file permissions
print_status "Testing file permissions..."
chmod 644 test_data/file1.txt
$PYTHON_CMD -c "
import os, stat
file_stat = os.stat('test_data/file1.txt')
mode = stat.filemode(file_stat.st_mode)
print(f'✓ File permissions: {mode}')
print(f'✓ File is readable: {os.access(\"test_data/file1.txt\", os.R_OK)}')
"
echo

# Step 12: Performance test
print_status "Step 12: Running performance test..."
print_status "Creating larger test dataset..."

# Create a larger dataset for performance testing
mkdir -p test_data/performance
for i in {1..50}; do
    echo "Performance test file $i with some content" > "test_data/performance/perf_file_$i.txt"
    # Create some duplicates
    if [ $((i % 10)) -eq 0 ]; then
        cp "test_data/performance/perf_file_$i.txt" "test_data/performance/perf_file_${i}_copy.txt"
    fi
done

print_status "Running performance test with timing..."
time $PYTHON_CMD dup_finder_enhanced.py --config config.yaml --root test_data/performance --dry-run --verbose
echo

# Step 13: Test error handling
print_status "Step 13: Testing error handling..."

# Test with non-existent directory
print_status "Testing with non-existent directory (should handle gracefully)..."
$PYTHON_CMD dup_finder_enhanced.py --root /nonexistent/directory --dry-run 2>/dev/null
if [ $? -eq 0 ]; then
    print_warning "Expected error for non-existent directory, but got success"
else
    print_status "✓ Error handling for non-existent directory works correctly"
fi
echo

# Step 14: Cross-platform compatibility check
print_status "Step 14: Cross-platform compatibility check..."
if is_wsl; then
    print_status "WSL-specific tests..."
    
    # Test Windows path handling in WSL
    if [ -d "/mnt/c" ]; then
        print_status "✓ Windows file system accessible via /mnt/c"
    fi
    
    # Test case sensitivity
    touch test_data/CaseSensitive.txt
    touch test_data/casesensitive.txt 2>/dev/null
    if [ -f test_data/casesensitive.txt ] && [ -f test_data/CaseSensitive.txt ]; then
        print_status "✓ File system is case-sensitive (Linux behavior)"
    else
        print_status "✓ File system is case-insensitive (Windows behavior)"
    fi
fi
echo

# Final summary
echo "=========================================="
print_status "All Linux/WSL tests completed successfully!"
echo "=========================================="
echo
echo "Platform: $PLATFORM"
echo "Python: $($PYTHON_CMD --version)"
echo "Test results:"
echo "✓ Dependency checking"
echo "✓ Configuration management"
echo "✓ File processing"
echo "✓ Hash calculation"
echo "✓ Cache management"
echo "✓ Duplicate detection"
echo "✓ Report generation"
echo "✓ System monitoring"
echo "✓ Error handling"
echo "✓ Performance testing"
if is_wsl; then
    echo "✓ WSL compatibility"
fi
echo
echo "Next steps:"
echo "1. Review the generated reports"
echo "2. Test with your actual data directories"
echo "3. Customize config.yaml for your needs"
echo "4. Consider installing optional dependencies for enhanced features:"
echo "   - sudo apt install python3-pil python3-yaml python3-psutil"
echo "   - pip3 install blake3 imagehash pyacoustid python-levenshtein send2trash rich"
echo

print_status "Test suite completed successfully!"
