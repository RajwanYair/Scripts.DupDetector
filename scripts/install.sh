#!/bin/bash
# Linux/WSL Installation Script for Duplicate File Finder
# Automatically installs all dependencies and sets up the environment

echo "=========================================="
echo "Duplicate File Finder - Linux Installer"
echo "=========================================="
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.7+ using your package manager:"
    echo "  Ubuntu/Debian: sudo apt update && sudo apt install python3 python3-pip"
    echo "  CentOS/RHEL:   sudo yum install python3 python3-pip"
    echo "  Arch:          sudo pacman -S python python-pip"
    exit 1
fi

echo "Python found:"
python3 --version
echo

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "Installing pip..."
    if command -v apt &> /dev/null; then
        sudo apt update && sudo apt install python3-pip
    elif command -v yum &> /dev/null; then
        sudo yum install python3-pip
    elif command -v pacman &> /dev/null; then
        sudo pacman -S python-pip
    else
        echo "Please install pip manually for your distribution"
        exit 1
    fi
fi

# Run setup and dependency check
echo "Step 1: Checking dependencies..."
python3 setup.py --detailed
if [ $? -ne 0 ]; then
    echo "ERROR: Dependency check failed"
    exit 1
fi
echo

# Install missing dependencies
echo "Step 2: Installing dependencies..."
python3 setup.py --install
if [ $? -ne 0 ]; then
    echo "WARNING: Some dependencies could not be installed automatically"
    echo "You may need to install them manually using pip3"
fi
echo

# Install recommended packages
echo "Step 3: Installing recommended packages..."
python3 -m pip install --user rich blake3 send2trash requests imagehash
echo

# Install system dependencies if needed
echo "Step 4: Installing system dependencies..."
if command -v apt &> /dev/null; then
    sudo apt update
    sudo apt install -y libmagic1 libmagic-dev
elif command -v yum &> /dev/null; then
    sudo yum install -y file-devel
elif command -v pacman &> /dev/null; then
    sudo pacman -S --noconfirm file
fi

# Run tests
echo "Step 5: Running tests..."
python3 setup.py --test --platform linux
if [ $? -ne 0 ]; then
    echo "WARNING: Some tests failed, but the application may still work"
fi
echo

# Make script executable
echo "Step 6: Making script executable..."
chmod +x duplicate_finder.py
echo

# Create symbolic link (optional)
echo "Step 7: Would you like to create a system-wide command? (y/n)"
read -r create_link
if [[ "$create_link" =~ ^[Yy]$ ]]; then
    echo "Creating symbolic link..."
    sudo ln -sf "$(pwd)/duplicate_finder.py" /usr/local/bin/duplicate-finder
    echo "You can now run 'duplicate-finder' from anywhere"
fi
echo

echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo
echo "You can now use the Duplicate File Finder:"
echo
echo "Basic usage:"
echo "  python3 duplicate_finder.py --help"
echo
echo "Scan a directory:"
echo "  python3 duplicate_finder.py --root ~/Documents --dry-run"
echo
echo "Interactive mode:"
echo "  python3 duplicate_finder.py --interactive --config config/config.yaml"
echo
echo "For more information, see docs/README.md"
echo
