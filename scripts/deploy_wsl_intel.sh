#!/bin/bash
"""
WSL Deployment Script for Enhanced Duplicate File Finder
Intel Corporate Environment with Proxy Configuration

This script deploys the Enhanced Duplicate File Finder on WSL with
Intel corporate proxy settings and enterprise features.

Usage:
    bash deploy_wsl_intel.sh [--configure-proxy] [--install-deps] [--test]
"""

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Intel Corporate Proxy Settings
INTEL_PROXY_SETTINGS=(
    "ALL_PROXY=socks5://proxy-dmz.intel.com:1080"
    "ftp_proxy=ftp://proxy-dmz.intel.com:21"
    "FTP_PROXY=ftp://proxy-dmz.intel.com:21"
    "http_proxy=http://proxy-dmz.intel.com:911"
    "HTTP_PROXY=http://proxy-dmz.intel.com:911"
    "https_proxy=https://proxy-dmz.intel.com:912"
    "HTTPS_PROXY=http://proxy-dmz.intel.com:912"
    "no_proxy=intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16"
    "NO_PROXY=intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16"
)

# Project information
PROJECT_NAME="Enhanced Duplicate File Finder"
PROJECT_DIR="$HOME/duplicate-finder-enterprise"
WINDOWS_PROJECT_DIR="/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/Scripts.DupDetector"

echo -e "${CYAN}🏢 Intel WSL Deployment - Enhanced Duplicate File Finder${NC}"
echo "=================================================================="
echo -e "Project: ${GREEN}$PROJECT_NAME${NC}"
echo -e "Target Directory: ${BLUE}$PROJECT_DIR${NC}"
echo -e "Windows Source: ${BLUE}$WINDOWS_PROJECT_DIR${NC}"
echo -e "Environment: ${YELLOW}WSL with Intel Corporate Proxy${NC}"
echo "=================================================================="

# Function to print status messages
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Function to configure Intel proxy settings
configure_intel_proxy() {
    echo -e "\n${CYAN}🌐 Configuring Intel Corporate Proxy Settings${NC}"
    echo "=================================================="
    
    # Set environment variables for current session
    for setting in "${INTEL_PROXY_SETTINGS[@]}"; do
        export "$setting"
        echo -e "${GREEN}✓${NC} $setting"
    done
    
    # Add to ~/.bashrc for persistence
    echo -e "\n# Intel Corporate Proxy Settings - Added $(date)" >> ~/.bashrc
    for setting in "${INTEL_PROXY_SETTINGS[@]}"; do
        echo "export $setting" >> ~/.bashrc
    done
    echo "# End Intel Proxy Settings" >> ~/.bashrc
    
    # Configure git proxy
    if command -v git &> /dev/null; then
        git config --global http.proxy http://proxy-dmz.intel.com:911
        git config --global https.proxy http://proxy-dmz.intel.com:912
        print_status "Git proxy configured"
    fi
    
    # Configure apt proxy
    sudo mkdir -p /etc/apt/apt.conf.d/
    sudo tee /etc/apt/apt.conf.d/95proxies > /dev/null << EOF
Acquire::http::Proxy "http://proxy-dmz.intel.com:911";
Acquire::https::Proxy "http://proxy-dmz.intel.com:912";
Acquire::ftp::Proxy "ftp://proxy-dmz.intel.com:21";
EOF
    print_status "APT proxy configured"
    
    # Configure pip proxy
    mkdir -p ~/.pip
    cat > ~/.pip/pip.conf << EOF
[global]
proxy = http://proxy-dmz.intel.com:911
trusted-host = pypi.org
               pypi.python.org
               files.pythonhosted.org
EOF
    print_status "pip proxy configured"
    
    # Test network connectivity
    echo -e "\n${BLUE}🧪 Testing Network Connectivity${NC}"
    if curl -s --connect-timeout 10 --proxy http://proxy-dmz.intel.com:911 http://httpbin.org/get > /dev/null; then
        print_status "Network connectivity through proxy: Working"
    else
        print_warning "Network connectivity test failed - will continue with offline installation"
    fi
}

# Function to copy project files from Windows
copy_project_files() {
    echo -e "\n${CYAN}📁 Copying Project Files from Windows${NC}"
    echo "============================================="
    
    # Create project directory
    mkdir -p "$PROJECT_DIR"
    cd "$PROJECT_DIR"
    
    # Copy files from Windows
    if [ -d "$WINDOWS_PROJECT_DIR" ]; then
        print_info "Copying files from Windows to WSL..."
        cp -r "$WINDOWS_PROJECT_DIR"/* . 2>/dev/null || {
            print_warning "Direct copy failed, trying alternative method..."
            rsync -av --exclude='__pycache__' --exclude='*.pyc' "$WINDOWS_PROJECT_DIR"/ . || {
                print_error "Failed to copy files from Windows directory"
                print_info "Please manually copy files to $PROJECT_DIR"
                exit 1
            }
        }
        print_status "Project files copied successfully"
    else
        print_error "Windows project directory not found: $WINDOWS_PROJECT_DIR"
        print_info "Please ensure the Windows project path is correct"
        exit 1
    fi
    
    # Set proper permissions
    chmod +x scripts/*.sh 2>/dev/null || true
    chmod +x *.py 2>/dev/null || true
    print_status "File permissions set"
}

# Function to install system dependencies
install_system_dependencies() {
    echo -e "\n${CYAN}📦 Installing System Dependencies${NC}"
    echo "==================================="
    
    # Update package lists
    print_info "Updating package lists..."
    sudo apt update || {
        print_warning "apt update failed, continuing with cached packages"
    }
    
    # Install Python and essential tools
    print_info "Installing Python and essential tools..."
    sudo apt install -y python3 python3-pip python3-venv python3-dev \
                        build-essential curl wget git vim nano \
                        software-properties-common || {
        print_warning "Some packages failed to install, continuing..."
    }
    
    # Install additional useful packages
    sudo apt install -y htop tree zip unzip jq \
                        libssl-dev libffi-dev || {
        print_warning "Optional packages failed to install, continuing..."
    }
    
    print_status "System dependencies installation completed"
}

# Function to create Python virtual environment
create_python_environment() {
    echo -e "\n${CYAN}🐍 Setting Up Python Environment${NC}"
    echo "=================================="
    
    cd "$PROJECT_DIR"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_info "Creating Python virtual environment..."
        python3 -m venv venv || {
            print_error "Failed to create virtual environment"
            exit 1
        }
        print_status "Virtual environment created"
    else
        print_info "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    print_info "Upgrading pip..."
    pip install --upgrade pip || {
        print_warning "pip upgrade failed, continuing with current version"
    }
    
    # Install project dependencies
    if [ -f "requirements.txt" ]; then
        print_info "Installing project dependencies..."
        pip install -r requirements.txt || {
            print_warning "Some dependencies failed to install"
            print_info "Trying individual installation..."
            
            # Try installing core dependencies individually
            CORE_DEPS=("pyyaml" "rich" "psutil" "send2trash" "requests" "pillow")
            for dep in "${CORE_DEPS[@]}"; do
                pip install "$dep" || print_warning "Failed to install $dep"
            done
        }
        print_status "Python dependencies installation completed"
    else
        print_warning "requirements.txt not found, skipping dependency installation"
    fi
}

# Function to configure enterprise features for Intel environment
configure_enterprise_features() {
    echo -e "\n${CYAN}🏢 Configuring Enterprise Features for Intel${NC}"
    echo "=============================================="
    
    cd "$PROJECT_DIR"
    
    # Update config.yaml with Intel proxy settings
    if [ -f "config/config.yaml" ]; then
        print_info "Updating enterprise configuration..."
        
        # Create backup
        cp config/config.yaml config/config.yaml.backup
        
        # Update proxy configuration in YAML
        cat > config/config_intel.yaml << EOF
# Enhanced Duplicate File Finder Configuration - Intel Corporate Environment
# Auto-generated on $(date)

# Scan Settings
scan:
  root_directory: "."
  follow_symlinks: false
  exclude_patterns:
    - "*.tmp"
    - "*.log"
    - ".git/*"
    - "node_modules/*"
    - "__pycache__/*"
    - "*.pyc"
    - "*.pyo"
    - ".vscode/*"
    - ".idea/*"
    - "Thumbs.db"
    - ".DS_Store"

# Enterprise Features Configuration - Intel Corporate
enterprise:
  enabled: true
  
  # Network Configuration with Intel Proxy
  network:
    network_timeout: 10  # Increased for corporate network
    retry_attempts: 3    # Increased for reliability
    connectivity_test_urls:
      - "http://httpbin.org/get"  # Use HTTP for proxy testing
      - "http://www.google.com"
    
    # Intel Corporate Proxy Configuration
    proxy:
      http: "http://proxy-dmz.intel.com:911"
      https: "http://proxy-dmz.intel.com:912"
      socks: "socks5://proxy-dmz.intel.com:1080"
      ftp: "ftp://proxy-dmz.intel.com:21"
      no_proxy:
        - "intel.com"
        - ".intel.com"
        - "localhost"
        - "127.0.0.0/8"
        - "10.0.0.0/8"
        - "192.168.0.0/16"
        - "134.134.0.0/16"
      
    # Package Manager Proxy Configuration
    package_managers:
      configure_pip: true
      configure_apt: true
      configure_git: true
  
  # Security Configuration
  security:
    user_mode: true
    selective_elevation: true
    validate_file_access: true
    backup_before_changes: true
    
  # Performance Optimization
  performance:
    fast_execution: true
    operation_timeout: 45       # Increased for corporate network
    max_retries: 3              # Increased for reliability
    parallel_workers: 2         # Conservative for WSL
    memory_optimization: true
    cache_optimization: true
    
  # Error Resilience
  error_handling:
    continue_on_error: true
    categorize_errors: true
    comprehensive_reporting: true
    auto_recovery: true
    
  # Corporate Environment Support
  corporate:
    detect_corporate_environment: true
    configure_certificates: true
    audit_logging: false
    compliance_reporting: false
    environment_name: "Intel Corporate WSL"
    
  # Production Deployment
  deployment:
    validation_enabled: true
    health_checks: true
    monitoring: false
    automatic_updates: false

# Performance Settings (adjusted for WSL)
performance:
  block_size: 65536
  mmap_threshold: 10485760
  max_workers: 2  # Conservative for WSL
  use_gpu: false
  chunk_size: 500

# Hashing & Fingerprinting
hashing:
  algorithm: "sha256"  # More compatible than blake3

# Logging
logging:
  enabled: true
  level: "INFO"
  file: "logs/duplicate_finder.log"
  max_size: "10MB"
  backup_count: 5
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Output
output:
  format: "json"
  file: "duplicates_report_intel.json"
  include_html: true
  include_csv: true
  timestamp: true

# Temporary Files
temp:
  directory: "/tmp/dupfinder_intel"
  prefix: "dupfinder_intel_"
  cleanup_on_exit: true
EOF
        
        print_status "Intel corporate configuration created: config/config_intel.yaml"
    else
        print_warning "config/config.yaml not found, skipping configuration update"
    fi
}

# Function to test the installation
test_installation() {
    echo -e "\n${CYAN}🧪 Testing Installation${NC}"
    echo "========================"
    
    cd "$PROJECT_DIR"
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Test basic import
    print_info "Testing basic module imports..."
    if python3 -c "import sys; sys.path.insert(0, 'src'); import enterprise_features; print('✓ Enterprise features imported successfully')"; then
        print_status "Module imports: Working"
    else
        print_warning "Module imports: Some issues detected"
    fi
    
    # Test enterprise features
    print_info "Testing enterprise features..."
    if python3 -c "import sys; sys.path.insert(0, 'src'); from enterprise_features import test_enterprise_features; test_enterprise_features()"; then
        print_status "Enterprise features: Working"
    else
        print_warning "Enterprise features: Some issues detected"
    fi
    
    # Test enhanced validation
    if [ -f "verify_enhanced_project.py" ]; then
        print_info "Running enhanced validation..."
        python3 verify_enhanced_project.py || print_warning "Validation completed with warnings"
    fi
    
    # Test setup script
    if [ -f "setup.py" ]; then
        print_info "Testing setup script with enterprise features..."
        python3 setup.py --enterprise || print_warning "Setup completed with warnings"
    fi
    
    print_status "Installation testing completed"
}

# Function to create WSL-specific scripts
create_wsl_scripts() {
    echo -e "\n${CYAN}📝 Creating WSL-Specific Scripts${NC}"
    echo "================================="
    
    cd "$PROJECT_DIR"
    
    # Create WSL startup script
    cat > start_dupfinder_wsl.sh << 'EOF'
#!/bin/bash
# Enhanced Duplicate File Finder - WSL Startup Script
# Intel Corporate Environment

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
cd "$HOME/duplicate-finder-enterprise"

# Activate virtual environment
source venv/bin/activate

# Run duplicate finder with Intel configuration
python3 duplicate_finder.py --config config/config_intel.yaml "$@"
EOF
    chmod +x start_dupfinder_wsl.sh
    
    # Create Intel-specific examples
    mkdir -p examples/intel
    
    cat > examples/intel/scan_home_directory.sh << 'EOF'
#!/bin/bash
# Example: Scan home directory for duplicates
# Intel Corporate WSL Environment

cd "$HOME/duplicate-finder-enterprise"
source venv/bin/activate

echo "🔍 Scanning home directory for duplicate files..."
python3 duplicate_finder.py \
    --config config/config_intel.yaml \
    --root "$HOME" \
    --dry-run \
    --verbose
EOF
    chmod +x examples/intel/scan_home_directory.sh
    
    cat > examples/intel/scan_specific_folder.sh << 'EOF'
#!/bin/bash
# Example: Scan specific folder with enterprise features
# Intel Corporate WSL Environment

if [ $# -eq 0 ]; then
    echo "Usage: $0 <directory_to_scan>"
    echo "Example: $0 /mnt/c/Users/username/Documents"
    exit 1
fi

SCAN_DIR="$1"

cd "$HOME/duplicate-finder-enterprise"
source venv/bin/activate

echo "🔍 Scanning $SCAN_DIR for duplicate files..."
python3 duplicate_finder.py \
    --config config/config_intel.yaml \
    --root "$SCAN_DIR" \
    --enterprise \
    --verbose
EOF
    chmod +x examples/intel/scan_specific_folder.sh
    
    print_status "WSL-specific scripts created"
}

# Function to create Intel documentation
create_intel_documentation() {
    echo -e "\n${CYAN}📚 Creating Intel-Specific Documentation${NC}"
    echo "========================================="
    
    cd "$PROJECT_DIR"
    mkdir -p docs/intel
    
    cat > docs/intel/INTEL_WSL_DEPLOYMENT.md << 'EOF'
# Intel WSL Deployment Guide

## Enhanced Duplicate File Finder - Intel Corporate Environment

This guide covers deployment and usage of the Enhanced Duplicate File Finder in Intel's corporate WSL environment with proxy configuration.

### Quick Start

1. **Start the application**:
   ```bash
   cd ~/duplicate-finder-enterprise
   ./start_dupfinder_wsl.sh --help
   ```

2. **Scan a directory**:
   ```bash
   ./start_dupfinder_wsl.sh --root /path/to/scan --dry-run
   ```

3. **Use Intel-specific examples**:
   ```bash
   ./examples/intel/scan_home_directory.sh
   ./examples/intel/scan_specific_folder.sh /mnt/c/Users/username/Documents
   ```

### Intel Proxy Configuration

The deployment automatically configures:
- HTTP Proxy: proxy-dmz.intel.com:911
- HTTPS Proxy: proxy-dmz.intel.com:912
- SOCKS5 Proxy: proxy-dmz.intel.com:1080
- FTP Proxy: proxy-dmz.intel.com:21
- No Proxy: intel.com domains and internal networks

### Enterprise Features

- **User-space security**: Runs securely without elevated privileges
- **Corporate network support**: Full Intel proxy integration
- **Error resilience**: Continues operation while collecting errors
- **Fast execution**: Optimized for corporate network latency
- **Comprehensive reporting**: Detailed reports with categorized results

### Troubleshooting

1. **Network issues**: Check proxy configuration and connectivity
2. **Permission errors**: Ensure running in user-space mode
3. **Performance issues**: Adjust worker count and timeouts in config
4. **Missing dependencies**: Re-run the deployment script

### Support

For issues specific to Intel environment, check:
- Network connectivity through corporate proxy
- File access permissions in WSL
- Virtual environment activation
- Configuration file validity
EOF

    print_status "Intel-specific documentation created"
}

# Main deployment function
main() {
    local configure_proxy=false
    local install_deps=false
    local test_install=false
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --configure-proxy)
                configure_proxy=true
                shift
                ;;
            --install-deps)
                install_deps=true
                shift
                ;;
            --test)
                test_install=true
                shift
                ;;
            --help)
                echo "Usage: $0 [--configure-proxy] [--install-deps] [--test]"
                echo "  --configure-proxy  Configure Intel corporate proxy settings"
                echo "  --install-deps     Install system dependencies"
                echo "  --test            Run installation tests"
                exit 0
                ;;
            *)
                print_warning "Unknown option: $1"
                shift
                ;;
        esac
    done
    
    # Start deployment
    print_info "Starting Intel WSL deployment..."
    
    # Always configure proxy for Intel environment
    configure_intel_proxy
    
    # Copy project files
    copy_project_files
    
    # Install system dependencies if requested or if packages are missing
    if $install_deps || ! command -v python3 &> /dev/null; then
        install_system_dependencies
    fi
    
    # Create Python environment
    create_python_environment
    
    # Configure enterprise features
    configure_enterprise_features
    
    # Create WSL-specific scripts
    create_wsl_scripts
    
    # Create Intel documentation
    create_intel_documentation
    
    # Test installation if requested
    if $test_install; then
        test_installation
    fi
    
    # Final success message
    echo -e "\n${GREEN}🎉 Intel WSL Deployment Complete!${NC}"
    echo "=================================================="
    echo -e "Project Location: ${BLUE}$PROJECT_DIR${NC}"
    echo -e "Configuration: ${BLUE}config/config_intel.yaml${NC}"
    echo -e "Quick Start: ${YELLOW}cd $PROJECT_DIR && ./start_dupfinder_wsl.sh --help${NC}"
    echo -e "Examples: ${YELLOW}ls examples/intel/${NC}"
    echo -e "Documentation: ${YELLOW}cat docs/intel/INTEL_WSL_DEPLOYMENT.md${NC}"
    echo "=================================================="
    echo -e "${CYAN}Enterprise features enabled with Intel corporate proxy configuration!${NC}"
}

# Run main function with all arguments
main "$@"
