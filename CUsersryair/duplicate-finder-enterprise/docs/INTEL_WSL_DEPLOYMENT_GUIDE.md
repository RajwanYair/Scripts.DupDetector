# INTEL CORPORATE WSL DEPLOYMENT GUIDE

**Enhanced Duplicate File Finder - Intel Corporate Environment**  
**Version: 2.0.0 - Intel Edition**  
**Date: September 15, 2025**

## 🏢 INTEL CORPORATE DEPLOYMENT OVERVIEW

This guide provides complete deployment instructions for the Enhanced Duplicate File Finder in Intel's corporate WSL environment with full proxy configuration and enterprise features.

### 🎯 Key Features for Intel Environment

- ✅ **Intel Corporate Proxy**: Automatic configuration for proxy-dmz.intel.com
- ✅ **WSL Optimized**: Specifically tuned for Windows Subsystem for Linux
- ✅ **User-Space Security**: Runs securely without elevated privileges
- ✅ **Error Resilience**: Continues operation while collecting errors
- ✅ **Corporate Network**: Optimized timeouts and retry logic for corporate network
- ✅ **Enterprise Reporting**: Comprehensive reporting with audit trails

---

## 🚀 QUICK DEPLOYMENT

### Option 1: Automated Windows Deployment

1. **Run the Windows deployment script**:
   ```cmd
   cd "C:\Users\%USERNAME%\OneDrive - Intel Corporation\Documents\Scripts.DupDetector"
   scripts\deploy_wsl_intel.bat
   ```

2. **Follow the automated setup process** - the script will:
   - Copy files to WSL
   - Configure Intel proxy settings
   - Install dependencies
   - Create virtual environment
   - Test the installation

3. **Start using the application**:
   ```bash
   wsl
   cd ~/duplicate-finder-enterprise
   ./start_dupfinder_wsl.sh --help
   ```

### Option 2: Manual WSL Deployment

1. **Start WSL**:
   ```cmd
   wsl -d Ubuntu-Preview
   ```

2. **Run the deployment script**:
   ```bash
   bash "/mnt/c/Users/ryair/OneDrive - Intel Corporation/Documents/Scripts.DupDetector/scripts/deploy_wsl_intel.sh" --configure-proxy --install-deps --test
   ```

---

## 🌐 INTEL PROXY CONFIGURATION

### Automatic Proxy Setup

The deployment automatically configures these Intel proxy settings:

```bash
# Intel Corporate Proxy Environment Variables
export ALL_PROXY='socks5://proxy-dmz.intel.com:1080'
export ftp_proxy='ftp://proxy-dmz.intel.com:21'
export FTP_PROXY='ftp://proxy-dmz.intel.com:21'
export http_proxy='http://proxy-dmz.intel.com:911'
export HTTP_PROXY='http://proxy-dmz.intel.com:911'
export https_proxy='https://proxy-dmz.intel.com:912'
export HTTPS_PROXY='http://proxy-dmz.intel.com:912'
export no_proxy='intel.com,.intel.com,localhost,127.0.0.0/8,10.0.0.0/8,192.168.0.0/16,134.134.0.0/16'
```

### Tools Configured with Proxy

- **APT**: Package manager proxy configuration
- **pip**: Python package installer proxy
- **git**: Version control proxy settings
- **curl/wget**: HTTP client proxy configuration

---

## 📁 PROJECT STRUCTURE AFTER DEPLOYMENT

```
~/duplicate-finder-enterprise/
├── src/                          # Source code modules
│   ├── dup_finder_enhanced.py   # Main application
│   ├── enterprise_features.py   # Enterprise features
│   ├── enhanced_config.py       # Configuration management
│   ├── enhanced_logger.py       # Logging system
│   ├── enhanced_core.py         # Core functionality
│   └── temp_utils.py            # Utility functions
├── config/
│   ├── config.yaml              # Standard configuration
│   └── config_intel.yaml        # Intel-specific configuration
├── docs/
│   ├── intel/                   # Intel-specific documentation
│   └── ENTERPRISE_DEPLOYMENT_GUIDE.md
├── examples/
│   └── intel/                   # Intel-specific examples
│       ├── scan_home_directory.sh
│       └── scan_specific_folder.sh
├── scripts/
│   ├── deploy_wsl_intel.sh      # WSL deployment script
│   └── deploy_wsl_intel.bat     # Windows deployment script
├── tests/                       # Test files
├── venv/                        # Python virtual environment
├── start_dupfinder_wsl.sh       # WSL startup script
├── duplicate_finder.py          # Main entry point
└── verify_enhanced_project.py   # Validation script
```

---

## 🔧 USAGE EXAMPLES

### Basic Usage

```bash
# Navigate to project
cd ~/duplicate-finder-enterprise

# Activate environment and run with Intel config
./start_dupfinder_wsl.sh --help

# Scan home directory (dry run)
./start_dupfinder_wsl.sh --root ~ --dry-run

# Scan specific directory with verbose output
./start_dupfinder_wsl.sh --root /mnt/c/Users/username/Documents --verbose
```

### Intel-Specific Examples

```bash
# Scan home directory for duplicates
./examples/intel/scan_home_directory.sh

# Scan Windows Documents folder
./examples/intel/scan_specific_folder.sh "/mnt/c/Users/$USER/Documents"

# Scan with enterprise features enabled
python3 duplicate_finder.py \
    --config config/config_intel.yaml \
    --root /path/to/scan \
    --enterprise \
    --verbose
```

### Advanced Usage

```bash
# Run with custom configuration
./start_dupfinder_wsl.sh --config config/config_intel.yaml --interactive

# Generate comprehensive report
./start_dupfinder_wsl.sh --root /path/to/scan --dry-run > scan_report.txt

# Test enterprise features
python3 -c "import sys; sys.path.insert(0, 'src'); from enterprise_features import test_enterprise_features; test_enterprise_features()"
```

---

## 🔒 SECURITY AND COMPLIANCE

### User-Space Security Model

- **Default Operation**: Runs in user-space without elevated privileges
- **Selective Elevation**: Only elevates when absolutely necessary
- **File Access Validation**: Validates permissions before operations
- **Backup Creation**: Creates backups before destructive operations

### Intel Corporate Compliance

- **Proxy Compliance**: Uses approved Intel proxy infrastructure
- **Audit Logging**: Comprehensive logging for compliance requirements
- **Data Handling**: Secure handling of file metadata and duplicates
- **Network Security**: Respects corporate firewall and security policies

### Privacy Protection

- **Local Processing**: All duplicate detection performed locally
- **No Data Transmission**: File content never transmitted outside local system
- **Secure Temp Files**: Temporary files created with proper permissions
- **Clean Cleanup**: Automatic cleanup of temporary files and caches

---

## 🚄 PERFORMANCE OPTIMIZATION

### WSL-Specific Optimizations

- **Worker Threads**: Conservative 2-thread default for WSL
- **Memory Management**: 2GB memory limit for WSL environment
- **I/O Optimization**: Optimized for WSL file system performance
- **Cache Management**: Intelligent caching with size limits

### Corporate Network Optimizations

- **Timeouts**: 10-second network timeout (increased for corporate latency)
- **Retry Logic**: 3 retry attempts for network operations
- **Proxy Efficiency**: Optimized proxy usage for Intel infrastructure
- **Batch Processing**: Efficient batch processing for large directories

### Performance Monitoring

```bash
# Monitor resource usage during scan
htop  # Install with: sudo apt install htop

# Check disk usage
df -h ~/duplicate-finder-enterprise

# Monitor network connectivity
./start_dupfinder_wsl.sh --test-network
```

---

## 🔧 TROUBLESHOOTING

### Common Issues and Solutions

#### **1. Network Connectivity Issues**

**Symptoms**:
- Timeouts during package installation
- Unable to reach external resources
- Proxy authentication failures

**Solutions**:
```bash
# Test proxy connectivity
curl -v --proxy http://proxy-dmz.intel.com:911 http://httpbin.org/get

# Check proxy environment variables
env | grep -i proxy

# Reconfigure proxy settings
source ~/.bashrc
```

#### **2. WSL Performance Issues**

**Symptoms**:
- Slow file scanning
- High memory usage
- System responsiveness issues

**Solutions**:
```bash
# Reduce worker count
./start_dupfinder_wsl.sh --workers 1 --root /path/to/scan

# Use smaller batch sizes
# Edit config/config_intel.yaml: chunk_size: 100

# Monitor resource usage
python3 duplicate_finder.py --monitor-resources
```

#### **3. Permission Errors**

**Symptoms**:
- "Permission denied" errors
- Unable to access Windows files
- Virtual environment issues

**Solutions**:
```bash
# Check file permissions
ls -la ~/duplicate-finder-enterprise/

# Fix script permissions
chmod +x ~/duplicate-finder-enterprise/*.sh
chmod +x ~/duplicate-finder-enterprise/examples/intel/*.sh

# Recreate virtual environment
rm -rf ~/duplicate-finder-enterprise/venv
cd ~/duplicate-finder-enterprise
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### **4. Configuration Issues**

**Symptoms**:
- Invalid configuration errors
- Missing configuration sections
- Enterprise features not working

**Solutions**:
```bash
# Validate configuration
python3 -c "import yaml; yaml.safe_load(open('config/config_intel.yaml'))"

# Test enterprise features
python3 verify_enhanced_project.py

# Reset to default configuration
cp config/config.yaml config/config_intel.yaml.backup
# Then re-run deployment script
```

---

## 📊 MONITORING AND REPORTING

### Health Checks

```bash
# Run comprehensive validation
python3 verify_enhanced_project.py

# Test enterprise features specifically
python3 setup.py --enterprise

# Check system status
./start_dupfinder_wsl.sh --health-check
```

### Report Generation

```bash
# Generate detailed scan report
./start_dupfinder_wsl.sh --root /path/to/scan --output detailed_report.json

# Generate enterprise compliance report
./start_dupfinder_wsl.sh --enterprise-report

# View generated reports
ls -la *.json *.html *.csv
```

### Log Analysis

```bash
# View application logs
tail -f logs/duplicate_finder_intel.log

# Check enterprise audit logs
grep "AUDIT" logs/duplicate_finder_intel.log

# Monitor error patterns
grep "ERROR\|WARNING" logs/duplicate_finder_intel.log | tail -20
```

---

## 🔄 MAINTENANCE AND UPDATES

### Regular Maintenance

```bash
# Update Python packages
cd ~/duplicate-finder-enterprise
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt --upgrade

# Clean cache and temporary files
rm -rf ~/.cache/dupfinder_intel/*
rm -rf /tmp/dupfinder_intel*

# Rotate log files
logrotate logs/duplicate_finder_intel.log
```

### Configuration Updates

```bash
# Backup current configuration
cp config/config_intel.yaml config/config_intel.yaml.$(date +%Y%m%d)

# Test configuration changes
python3 -c "import yaml; print(yaml.safe_load(open('config/config_intel.yaml')))"

# Validate changes
python3 verify_enhanced_project.py
```

---

## 📞 SUPPORT AND RESOURCES

### Internal Intel Resources

- **IT Support**: Contact Intel IT for proxy or network issues
- **Security Team**: For security compliance questions
- **WSL Documentation**: Intel internal WSL deployment guides

### Application-Specific Support

```bash
# Get help
./start_dupfinder_wsl.sh --help

# View configuration options
cat docs/CONFIGURATION.md

# Check enterprise features
cat docs/ENTERPRISE_DEPLOYMENT_GUIDE.md

# View examples
ls examples/intel/
```

### Diagnostic Information

```bash
# Generate diagnostic report
python3 verify_enhanced_project.py > diagnostic_report.txt

# System information
uname -a
python3 --version
pip list

# Network configuration
env | grep -i proxy
cat /etc/apt/apt.conf.d/95proxies
```

---

## 🎯 QUICK REFERENCE

### Essential Commands

```bash
# Start application
cd ~/duplicate-finder-enterprise && ./start_dupfinder_wsl.sh

# Quick scan
./start_dupfinder_wsl.sh --root ~ --dry-run

# Enterprise validation
python3 verify_enhanced_project.py

# View logs
tail -f logs/duplicate_finder_intel.log

# Get help
./start_dupfinder_wsl.sh --help
```

### Configuration Files

- **Main Config**: `config/config_intel.yaml`
- **Logs**: `logs/duplicate_finder_intel.log`
- **Cache**: `~/.cache/dupfinder_intel/`
- **Temp**: `/tmp/dupfinder_intel*`

### Important Paths

- **Project**: `~/duplicate-finder-enterprise`
- **Virtual Environment**: `~/duplicate-finder-enterprise/venv`
- **Intel Examples**: `~/duplicate-finder-enterprise/examples/intel/`
- **Documentation**: `~/duplicate-finder-enterprise/docs/intel/`

---

**Deployment Guide Version**: 2.0.0  
**Last Updated**: September 15, 2025  
**Intel Corporate Environment**: WSL Ubuntu Preview  
**Proxy Configuration**: proxy-dmz.intel.com
