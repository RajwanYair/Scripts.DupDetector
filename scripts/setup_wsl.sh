#!/bin/bash
# WSL Setup Script for Duplicate Detector
# Run this script in WSL to set up the development environment

set -e  # Exit on error

echo "==================================================="
echo "  Duplicate Detector - WSL Setup"
echo "==================================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if running in WSL
if ! grep -q Microsoft /proc/version; then
    echo -e "${RED}Error: This script must be run in WSL${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Running in WSL${NC}"
echo ""

# Get project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "Project directory: $PROJECT_DIR"
echo ""

# Ask if user wants to copy to native filesystem
echo -e "${YELLOW}Performance Tip:${NC} Working in native WSL filesystem is 2-3x faster"
echo "Current path: $PROJECT_DIR"

if [[ "$PROJECT_DIR" == /mnt/* ]]; then
    echo -e "${YELLOW}You are on Windows filesystem (/mnt/c)${NC}"
    read -p "Copy project to ~/projects/ for better performance? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        mkdir -p ~/projects
        echo "Copying project to ~/projects/Scripts.DupDetector..."
        cp -r "$PROJECT_DIR" ~/projects/
        PROJECT_DIR=~/projects/Scripts.DupDetector
        cd "$PROJECT_DIR"
        echo -e "${GREEN}✓ Project copied to native filesystem${NC}"
    fi
fi

cd "$PROJECT_DIR"
echo ""

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 not found${NC}"
    echo "Install with: sudo apt install python3 python3-pip python3-venv"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
echo ""

# Check pip
echo "Checking pip..."
if ! python3 -m pip --version &> /dev/null; then
    echo -e "${YELLOW}Installing pip...${NC}"
    sudo apt update
    sudo apt install -y python3-pip
fi
echo -e "${GREEN}✓ pip available${NC}"
echo ""

# Create virtual environment
echo "Setting up virtual environment..."
if [ -d ".venv_wsl" ]; then
    echo -e "${YELLOW}Virtual environment already exists${NC}"
    read -p "Remove and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf .venv_wsl
        python3 -m venv .venv_wsl
        echo -e "${GREEN}✓ Virtual environment recreated${NC}"
    fi
else
    python3 -m venv .venv_wsl
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv_wsl/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Upgrading pip, setuptools, and wheel..."
pip install --upgrade pip setuptools wheel -q
echo -e "${GREEN}✓ Package managers upgraded${NC}"
echo ""

# Install dependencies
echo "Installing project dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# List installed packages
echo "Installed packages:"
pip list | grep -E "xxhash|blake3|PyYAML|psutil|rich|fastapi|pytest"
echo ""

# Run setup validation
echo "Running setup validation..."
python3 setup.py --test
echo ""

# Create test directory
echo "Creating test directory..."
mkdir -p /tmp/dup_detector_test
echo "Test content 1" > /tmp/dup_detector_test/file1.txt
echo "Test content 1" > /tmp/dup_detector_test/file2.txt
echo "Different content" > /tmp/dup_detector_test/file3.txt
echo -e "${GREEN}✓ Test directory created${NC}"
echo ""

# Run test scan
echo "Running test scan..."
python3 dup-detector.py scan --root /tmp/dup_detector_test --benchmark
echo ""

# Clean up test directory
rm -rf /tmp/dup_detector_test
echo -e "${GREEN}✓ Test cleanup complete${NC}"
echo ""

# Add activation to bashrc
echo "==================================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "==================================================="
echo ""
echo "To activate the environment in future sessions:"
echo "  cd $PROJECT_DIR"
echo "  source .venv_wsl/bin/activate"
echo ""
echo "Or add to ~/.bashrc for auto-activation:"
echo "  echo 'source $PROJECT_DIR/.venv_wsl/bin/activate' >> ~/.bashrc"
echo ""
echo "Quick start commands:"
echo "  python3 dup-detector.py scan --root ~/Documents --benchmark"
echo "  python3 dup-detector.py validate --check-all"
echo "  python3 dup-detector.py gui --web --port 8000"
echo "  python3 -m pytest tests/ -v"
echo ""
echo -e "${GREEN}Happy scanning! 🚀${NC}"
