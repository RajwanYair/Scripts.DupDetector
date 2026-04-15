# Production Deployment Guide

This document provides instructions for deploying the Enhanced Duplicate File Finder in production environments.

## 🚀 Production Readiness Checklist

- ✅ **Code Quality**: All modules pass import tests and verification
- ✅ **Documentation**: Complete and up-to-date documentation
- ✅ **Testing**: Cross-platform compatibility verified
- ✅ **Configuration**: External configuration system implemented
- ✅ **Dependencies**: Automated dependency management available
- ✅ **Cleanup**: All clutter and temporary files removed
- ✅ **Version Control**: Proper version management implemented

## 📋 System Requirements

### Minimum Requirements
- **Python**: 3.7 or higher
- **Operating System**: Windows 10+, Linux (any modern distribution), macOS 10.14+, WSL 1/2
- **Memory**: 512 MB RAM
- **Storage**: 50 MB free space (plus space for reports and cache)
- **Permissions**: Read access to scan directories, write access to output directory

### Recommended for Production
- **Python**: 3.9 or higher
- **Memory**: 2 GB RAM or higher
- **Storage**: 1 GB free space for cache and reports
- **CPU**: Multi-core processor for parallel processing

## 🔧 Installation Instructions

### ✨ Portable Package Features
- **Zero Configuration**: Works out-of-the-box in any directory
- **Cross-Platform Temp Management**: Automatically uses `/tmp/` (Linux/WSL) or `c:\temp\` (Windows)
- **Smart Fallbacks**: Falls back to user temp directories if preferred locations unavailable
- **No Hard-Coded Paths**: All paths are dynamically resolved based on package location

### Option 1: Automated Installation (Recommended)

#### Windows
```cmd
# Download and run the installer
scripts\install.bat
```

#### Linux/WSL/macOS
```bash
# Make installer executable and run
chmod +x scripts/install.sh
./scripts/install.sh
```

### Option 2: Manual Installation

1. **Verify Python Installation**
   ```bash
   python --version  # Should be 3.7+
   ```

2. **Install Dependencies**
   ```bash
   python setup.py --install
   ```

3. **Verify Installation**
   ```bash
   python verify_project.py
   ```

## ⚙️ Configuration for Production

### 1. Create Production Configuration

Copy and customize the configuration file:
```bash
cp config/config.yaml config/production.yaml
```

### 2. Key Production Settings

```yaml
# Production-optimized configuration
scan:
  root_directory: "/data/to/scan"
  max_file_size: 10737418240  # 10 GB limit
  
processing:
  hash_algorithm: "blake3"  # Fastest option
  max_workers: 8           # Adjust based on CPU cores
  memory_limit: 2147483648 # 2 GB limit
  
cache:
  enabled: true
  location: null          # Uses cross-platform default
  max_size: 1073741824    # 1 GB cache
  
temp:
  directory: null         # Auto-detects /tmp or c:\temp
  cleanup_on_exit: true
  
output:
  reports:
    json_file: "/var/log/dupfinder/report.json"
    csv_file: "/var/log/dupfinder/report.csv"
    html_file: "/var/log/dupfinder/report.html"
  
security:
  safe_mode: true
  backup_before_delete: true
  
logging:
  level: "INFO"
  file: "/var/log/dupfinder/app.log"
  max_size: 10485760      # 10 MB log files
  backup_count: 5
```

### 3. Environment Variables

Set environment variables for sensitive data:
```bash
export EMAIL_PASSWORD="your_email_password"
export WEBHOOK_URL="https://your-webhook-url.com"
export AWS_ACCESS_KEY_ID="your_aws_key"
export AWS_SECRET_ACCESS_KEY="your_aws_secret"
```

## 🏃‍♂️ Running in Production

### Basic Usage
```bash
python duplicate_finder.py --config config/production.yaml --dry-run
```

### Scheduled Execution
```bash
# Create a cron job for regular scanning
0 2 * * 0 /usr/bin/python3 /path/to/duplicate_finder.py --config /path/to/production.yaml
```

### Batch Processing
```bash
# Process multiple directories
for dir in /data1 /data2 /data3; do
    python duplicate_finder.py --root "$dir" --config config/production.yaml
done
```

## 📊 Monitoring and Logging

### Log Locations
- **Application logs**: Configured in YAML (`logging.file`)
- **Error logs**: Same location with `.error` suffix
- **Reports**: Configured in YAML (`output.reports`)

### Monitoring Commands
```bash
# Check application status
tail -f /var/log/dupfinder/app.log

# Monitor system resources
python -c "from src.enhanced_core import SystemMonitor; m = SystemMonitor(); print(m.get_stats())"

# Verify cache health
python setup.py --test --detailed
```

## 🔒 Security Considerations

### File Permissions
```bash
# Secure configuration files
chmod 600 config/production.yaml

# Secure log directory
chmod 750 /var/log/dupfinder
```

### Network Security
- Use HTTPS for webhook notifications
- Encrypt email credentials
- Use IAM roles for cloud storage access

### Data Protection
- Enable backup before deletion
- Use safe mode for interactive confirmation
- Implement proper audit logging

## 🚨 Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   # Fix: Ensure proper permissions
   chmod +x duplicate_finder.py
   chown -R user:group /var/log/dupfinder
   ```

2. **Memory Issues**
   ```bash
   # Fix: Reduce memory limits in config
   memory_limit: 536870912  # 512 MB
   max_workers: 2           # Fewer workers
   ```

3. **Cache Corruption**
   ```bash
   # Fix: Clear cache
   rm -rf /var/cache/dupfinder/.dup_cache.db
   ```

### Performance Tuning

1. **CPU Optimization**
   - Set `max_workers` to number of CPU cores
   - Use `blake3` hash algorithm for speed

2. **Memory Optimization**
   - Set appropriate `memory_limit`
   - Enable `memory_efficient` mode

3. **Storage Optimization**
   - Use SSD for cache storage
   - Enable cache compression

## 📈 Scaling for Large Deployments

### Enterprise Configuration
```yaml
processing:
  max_workers: 16
  memory_limit: 8589934592  # 8 GB
  parallel_processing: true
  
cache:
  max_size: 10737418240     # 10 GB cache
  compression: true
  
performance:
  chunk_size: 1048576       # 1 MB chunks
  io_timeout: 300           # 5 minutes
```

### Distributed Processing
For very large datasets, consider:
- Running multiple instances on different directories
- Using cloud storage backends
- Implementing job queuing systems

## 📞 Support and Maintenance

### Regular Maintenance
- Monitor log file sizes and rotate as needed
- Clean cache periodically if storage is limited
- Update dependencies monthly for security

### Backup Strategy
- Backup configuration files
- Backup important scan results
- Keep versioned backups of the application

### Updates
```bash
# Check for updates
python setup.py --version-check

# Update dependencies
python setup.py --update-deps
```

## 📝 License and Compliance

This software is provided under the MIT License. Ensure compliance with:
- Data protection regulations (GDPR, CCPA)
- Corporate data handling policies
- Audit and logging requirements

---

## 🏢 ENTERPRISE FEATURES

### Key Enterprise Enhancements

#### ✅ **User-Space Security Model**
- **Default User-Space Execution**: Runs in user-space by default for enhanced security
- **Selective Privilege Escalation**: Only elevates privileges when absolutely necessary
- **Security Validation**: Comprehensive file access and permission validation
- **Audit Trails**: Optional enterprise audit logging capabilities

#### ✅ **Corporate Network Integration**
- **Automatic Proxy Detection**: Detects Windows system proxy settings automatically
- **Multi-Protocol Proxy Support**: HTTP, HTTPS, and SOCKS5 proxy configuration
- **Corporate Certificate Handling**: Support for enterprise certificate authorities
- **Package Manager Configuration**: Automatic proxy setup for pip, apt, and other tools

#### ✅ **Error Resilience Framework**
- **Categorized Error Collection**: Errors, warnings, and successes tracked separately
- **Continuation Logic**: Application continues running while collecting errors
- **Comprehensive Reporting**: Detailed error reports with actionable insights
- **Auto-Recovery**: Intelligent recovery suggestions and automated fallbacks

#### ✅ **Fast Execution Optimization**
- **Reduced Timeouts**: 5-second network timeouts for fast execution
- **Optimized Retry Logic**: Maximum 2 retry attempts to prevent hanging
- **Parallel Processing**: Configurable worker pools for performance
- **Smart Caching**: Intelligent resource caching and management

### Enterprise Configuration

The enterprise features are configured through the main `config/config.yaml` file:

```yaml
# Enterprise Features Configuration
enterprise:
  enabled: true
  
  # Network Configuration
  network:
    network_timeout: 5          # Fast execution: 5 seconds
    retry_attempts: 2           # Maximum 2 attempts
    
    # Corporate Proxy Configuration
    proxy:
      http: null                # Auto-detect or set manually
      https: null               # Auto-detect or set manually
      no_proxy:
        - "localhost"
        - "127.0.0.1"
        - "*.local"
        - "*.internal"
      
  # Security Configuration
  security:
    user_mode: true             # Default to user-space execution
    selective_elevation: true   # Only elevate when necessary
    validate_file_access: true  # Validate file permissions
    backup_before_changes: true # Create backups
    
  # Performance Optimization
  performance:
    fast_execution: true        # Enable fast execution mode
    operation_timeout: 30       # 30 seconds for operations
    max_retries: 2              # Maximum retry attempts
    parallel_workers: 4         # Number of parallel workers
    
  # Error Resilience
  error_handling:
    continue_on_error: true     # Continue while collecting errors
    categorize_errors: true     # Categorize by type and severity
    comprehensive_reporting: true # Generate detailed reports
    auto_recovery: true         # Attempt automatic recovery
```

### Corporate Deployment Scenarios

#### Standard Corporate Desktop
**Environment**: Windows corporate desktop with proxy

```yaml
enterprise:
  enabled: true
  network:
    proxy:
      # Proxy will be auto-detected from Windows settings
      no_proxy: ["localhost", "*.corporate.internal"]
  security:
    user_mode: true
  performance:
    fast_execution: true
```

#### Linux Server Environment
**Environment**: Linux server with corporate proxy and security policies

```yaml
enterprise:
  enabled: true
  network:
    proxy:
      http: "http://proxy.corporate.com:8080"
      https: "http://proxy.corporate.com:8080"
  security:
    user_mode: true
    selective_elevation: true
  corporate:
    audit_logging: true
    compliance_reporting: true
```

**For additional support, refer to:**
- [Configuration Guide](CONFIGURATION.md)
- [API Documentation](API.md)
- [Change Log](CHANGELOG.md)
- [Intel WSL Deployment Guide](INTEL_WSL_DEPLOYMENT_GUIDE.md)
