#!/bin/bash
# Cross-platform setup script for Linux/WSL/macOS

set -e

echo "========================================"
echo "  Duplicate Detector - Setup & Verify"
echo "========================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Find Python
find_python() {
    for cmd in python3 python; do
        if command -v $cmd &> /dev/null; then
            echo -e "${GREEN}✓ Found Python: $cmd ($($cmd --version))${NC}"
            echo $cmd
            return 0
        fi
    done
    
    echo -e "${RED}✗ Python not found. Please install Python 3.8+${NC}"
    return 1
}

# Test module
test_module() {
    local python_cmd=$1
    local module=$2
    
    if $python_cmd -c "import $module" 2>/dev/null; then
        return 0
    else
        return 1
    fi
}

# Main setup
PYTHON=$(find_python) || exit 1

echo ""
echo -e "${CYAN}Installing dependencies...${NC}"

# Upgrade pip
$PYTHON -m pip install --upgrade pip setuptools wheel --quiet --user

# Install requirements
if [ -f "requirements.txt" ]; then
    $PYTHON -m pip install -r requirements.txt --quiet --user
fi

# Install high-performance hashers
echo -e "${CYAN}Installing high-performance hashers...${NC}"
$PYTHON -m pip install xxhash blake3 --quiet --user

echo -e "${GREEN}✓ Dependencies installed${NC}"

# Verify imports
echo ""
echo -e "${CYAN}Verifying Python modules...${NC}"

declare -A modules=(
    ["yaml"]="PyYAML"
    ["psutil"]="psutil"
    ["xxhash"]="xxhash (high-performance)"
    ["blake3"]="blake3 (high-performance)"
    ["tqdm"]="tqdm"
    ["rich"]="rich"
)

all_good=true
for module in "${!modules[@]}"; do
    if test_module $PYTHON $module; then
        echo -e "  ${GREEN}✓ ${modules[$module]}${NC}"
    else
        echo -e "  ${RED}✗ ${modules[$module]}${NC}"
        all_good=false
    fi
done

# Run verification
if [ "$all_good" = true ]; then
    echo ""
    echo -e "${CYAN}Running Sprint 1 verification...${NC}"
    
    if [ -f "verify_sprint1.py" ]; then
        $PYTHON verify_sprint1.py
    else
        echo -e "${YELLOW}  ⚠ verify_sprint1.py not found${NC}"
    fi
else
    echo ""
    echo -e "${YELLOW}⚠ Some modules missing. Install with:${NC}"
    echo "  $PYTHON -m pip install -r requirements.txt xxhash blake3 --user"
fi

# Summary
echo ""
echo "========================================"
echo "  Setup Complete"
echo "========================================"
echo ""

if [ "$all_good" = true ]; then
    echo -e "${GREEN}✓ System ready to use${NC}"
    echo ""
    echo -e "${CYAN}Quick commands:${NC}"
    echo "  $PYTHON verify_sprint1.py                      # Verify features"
    echo "  $PYTHON tests/benchmark_performance.py         # Run benchmarks"
    echo "  $PYTHON src/high_performance_hash.py <file>    # Hash a file"
fi

echo ""
echo "========================================"
echo ""
