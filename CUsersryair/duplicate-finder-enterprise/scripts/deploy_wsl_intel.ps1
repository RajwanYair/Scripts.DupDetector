# PowerShell script for Intel WSL deployment
# Enhanced Duplicate File Finder - Intel Corporate Environment

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host " Enhanced Duplicate File Finder - Intel WSL Manual Deployment" -ForegroundColor Cyan
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# Get current directory (project root)
$projectRoot = Split-Path -Parent $PSScriptRoot
Write-Host "Project Root: $projectRoot" -ForegroundColor Blue

# Create deployment commands for WSL
$wslCommands = @"
# Intel WSL Deployment Commands
echo "🏢 Starting Intel WSL deployment..."

# Set Intel proxy environment variables
export ALL_PROXY='socks5://proxy-dmz.intel.com:1080'
export ftp_proxy='ftp://proxy-dmz.intel.com:21'
export FTP_PROXY='ftp://proxy-dmz.intel.com:21'
export http_proxy='http://proxy-dmz.intel.com:911'
export HTTP_PROXY='http://proxy-dmz.intel.com:911'
export https_proxy='https://proxy-dmz.intel.com:912'
export HTTPS_PROXY='http://proxy-dmz.intel.com:912'
export no_proxy='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'
export NO_PROXY='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'

echo "✅ Intel proxy variables set"

# Create project directory
mkdir -p `$HOME/duplicate-finder-enterprise
cd `$HOME/duplicate-finder-enterprise

# Copy files from Windows mount
echo "📁 Copying project files..."
cp -r "/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/Scripts.DupDetector"/* . 2>/dev/null || {
    echo "⚠️  Direct copy failed, trying alternative..."
    rsync -av --exclude='__pycache__' --exclude='*.pyc' "/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/Scripts.DupDetector"/ . || {
        echo "❌ Failed to copy files. Please copy manually."
        exit 1
    }
}

echo "✅ Files copied successfully"

# Set permissions
chmod +x *.py 2>/dev/null || true
chmod +x scripts/*.sh 2>/dev/null || true
chmod +x scripts/*.bat 2>/dev/null || true

# Add proxy settings to .bashrc
echo "" >> `$HOME/.bashrc
echo "# Intel Corporate Proxy Settings - Added `$(date)" >> `$HOME/.bashrc
echo "export ALL_PROXY='socks5://proxy-dmz.intel.com:1080'" >> `$HOME/.bashrc
echo "export ftp_proxy='ftp://proxy-dmz.intel.com:21'" >> `$HOME/.bashrc
echo "export FTP_PROXY='ftp://proxy-dmz.intel.com:21'" >> `$HOME/.bashrc
echo "export http_proxy='http://proxy-dmz.intel.com:911'" >> `$HOME/.bashrc
echo "export HTTP_PROXY='http://proxy-dmz.intel.com:911'" >> `$HOME/.bashrc
echo "export https_proxy='https://proxy-dmz.intel.com:912'" >> `$HOME/.bashrc
echo "export HTTPS_PROXY='http://proxy-dmz.intel.com:912'" >> `$HOME/.bashrc
echo "export no_proxy='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'" >> `$HOME/.bashrc
echo "export NO_PROXY='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'" >> `$HOME/.bashrc
echo "# End Intel Proxy Settings" >> `$HOME/.bashrc

echo "✅ Proxy settings added to .bashrc"

# Install system dependencies
echo "📦 Installing system dependencies..."
sudo apt update || echo "⚠️  apt update failed, continuing..."
sudo apt install -y python3 python3-pip python3-venv python3-dev build-essential || echo "⚠️  Some packages failed to install"

# Create virtual environment
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install pyyaml rich psutil send2trash requests pillow || echo "⚠️  Some Python packages failed to install"

# Create startup script
cat > start_dupfinder_intel.sh << 'EOF'
#!/bin/bash
# Enhanced Duplicate File Finder - Intel WSL Startup Script

# Set Intel proxy environment
export ALL_PROXY='socks5://proxy-dmz.intel.com:1080'
export ftp_proxy='ftp://proxy-dmz.intel.com:21'
export FTP_PROXY='ftp://proxy-dmz.intel.com:21'
export http_proxy='http://proxy-dmz.intel.com:911'
export HTTP_PROXY='http://proxy-dmz.intel.com:911'
export https_proxy='https://proxy-dmz.intel.com:912'
export HTTPS_PROXY='http://proxy-dmz.intel.com:912'
export no_proxy='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'
export NO_PROXY='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'

# Navigate to project directory
cd "`$HOME/duplicate-finder-enterprise" || { echo "❌ Project directory not found"; exit 1; }

# Activate virtual environment
source venv/bin/activate || { echo "❌ Virtual environment not found"; exit 1; }

# Run duplicate finder with Intel configuration
python3 duplicate_finder.py --config config/config_intel.yaml "`$@"
EOF

chmod +x start_dupfinder_intel.sh

echo "✅ Startup script created"

# Create examples directory
mkdir -p examples/intel

# Create Intel-specific example scripts
cat > examples/intel/scan_home.sh << 'EOF'
#!/bin/bash
# Scan home directory for duplicates - Intel Edition
cd "`$HOME/duplicate-finder-enterprise"
source venv/bin/activate
echo "🔍 Scanning home directory for duplicates..."
python3 duplicate_finder.py --config config/config_intel.yaml --root "`$HOME" --dry-run --verbose
EOF

cat > examples/intel/scan_documents.sh << 'EOF'
#!/bin/bash
# Scan Windows Documents folder - Intel Edition
cd "`$HOME/duplicate-finder-enterprise"
source venv/bin/activate
DOCS_DIR="/mnt/c/Users/`$USER/Documents"
if [ -d "`$DOCS_DIR" ]; then
    echo "🔍 Scanning Windows Documents folder..."
    python3 duplicate_finder.py --config config/config_intel.yaml --root "`$DOCS_DIR" --dry-run --verbose
else
    echo "❌ Windows Documents folder not found: `$DOCS_DIR"
fi
EOF

chmod +x examples/intel/*.sh

echo "✅ Example scripts created"

# Test the installation
echo "🧪 Testing installation..."
python3 --version
echo ""
echo "Testing module imports..."
python3 -c "import sys; sys.path.insert(0, 'src'); import enterprise_features; print('✅ Enterprise features module loaded')" || echo "⚠️  Enterprise features module not found"

echo ""
echo "🎉 Intel WSL deployment completed!"
echo "============================================"
echo "Project location: `$HOME/duplicate-finder-enterprise"
echo "Quick start: ./start_dupfinder_intel.sh --help"
echo "Examples: ls examples/intel/"
echo ""
echo "To scan your home directory:"
echo "  ./examples/intel/scan_home.sh"
echo ""
echo "To scan Windows Documents:"
echo "  ./examples/intel/scan_documents.sh"
echo ""
echo "For manual usage:"
echo "  source venv/bin/activate"
echo "  python3 duplicate_finder.py --config config/config_intel.yaml --help"
echo "============================================"
"@

# Write the commands to a temporary script file
$tempScript = "$env:TEMP\intel_wsl_deploy.sh"
$wslCommands | Out-File -FilePath $tempScript -Encoding UTF8

Write-Host "Created deployment script: $tempScript" -ForegroundColor Green
Write-Host ""
Write-Host "Running WSL deployment..." -ForegroundColor Yellow

# Execute the script in WSL
wsl bash $tempScript

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ WSL deployment completed successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host " Quick Start Commands" -ForegroundColor Cyan
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Start WSL and navigate to project:" -ForegroundColor Yellow
    Write-Host "  wsl" -ForegroundColor White
    Write-Host "  cd ~/duplicate-finder-enterprise" -ForegroundColor White
    Write-Host ""
    Write-Host "Run the application:" -ForegroundColor Yellow
    Write-Host "  ./start_dupfinder_intel.sh --help" -ForegroundColor White
    Write-Host ""
    Write-Host "Scan home directory:" -ForegroundColor Yellow
    Write-Host "  ./examples/intel/scan_home.sh" -ForegroundColor White
    Write-Host ""
    Write-Host "Scan Windows Documents:" -ForegroundColor Yellow
    Write-Host "  ./examples/intel/scan_documents.sh" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "❌ WSL deployment encountered issues" -ForegroundColor Red
    Write-Host "Check the output above for details" -ForegroundColor Yellow
}

# Clean up temporary script
Remove-Item $tempScript -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
