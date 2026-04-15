# Enhanced Duplicate File Finder

[![Production Ready](https://img.shields.io/badge/Status-Production%20Ready-green.svg)](https://github.com)
[![Version](https://img.shields.io/badge/Version-2.0.0-blue.svg)](docs/CHANGELOG.md)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20WSL-lightgrey.svg)](docs/README.md)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive, cross-platform duplicate file finder with advanced features, external configuration, and robust dependency management.

**🚀 Production Ready** - Fully tested, documented, and optimized for production deployment.

## Features

### Core Functionality
- **Multi-algorithm hashing**: BLAKE3, SHA-256, SHA-1, MD5 support
- **Incremental caching**: SQLite-based persistent cache for faster subsequent runs
- **Memory-efficient processing**: Memory mapping for large files, configurable memory limits
- **Cross-platform support**: Windows, Linux, macOS, and WSL compatibility
- **External configuration**: YAML/JSON configuration files with environment variable substitution
- **Structured logging**: Multiple log levels, file rotation, colored console output

### Advanced Features
- **Perceptual hashing**: Image and audio similarity detection
- **Fuzzy matching**: Content-based similarity detection using Levenshtein distance
- **Cloud storage support**: AWS S3, Azure Blob Storage, Google Cloud Storage
- **GPU acceleration**: OpenCL-based fingerprinting for supported hardware
- **Progress tracking**: Rich progress bars and detailed status reporting
- **Safe operations**: Trash/recycle bin integration, backup before deletion

### Output & Reporting
- **Multiple report formats**: JSON, CSV, HTML reports
- **Interactive mode**: Manual file selection for deletion
- **Script generation**: Automated removal scripts for batch operations
- **Notifications**: Email (SMTP) and webhook notifications
- **Detailed statistics**: Processing metrics and performance data

### Security & Safety
- **Path validation**: Maximum path length limits, extension filtering
- **Safe mode**: Read-only operations when enabled
- **Input sanitization**: Comprehensive path and pattern validation
- **Backup support**: Optional backup before file deletion

## Quick Start

### 1. Install Dependencies

Run the setup script to check and install dependencies:

```bash
# Check dependencies and system compatibility
python setup.py

# Auto-install missing dependencies (optional)
python setup.py --install

# Run tests
python setup.py --test
```

### 2. Basic Usage

```bash
# Scan current directory with default settings
python dup_finder_enhanced.py

# Scan specific directory with custom config
python dup_finder_enhanced.py --config config.yaml --root /path/to/scan

# Dry run (no changes made)
python dup_finder_enhanced.py --root /data --dry-run

# Interactive mode
python dup_finder_enhanced.py --interactive --verbose
```

### 3. Configuration

Create and customize `config.yaml`:

```yaml
scan:
  root_directory: "/path/to/scan"
  exclude_patterns:
    - "*.tmp"
    - "*.log"
    - ".git/*"
  
performance:
  max_workers: 4
  use_gpu: false
  
hashing:
  algorithm: "blake3"
  use_perceptual: true
  
output:
  dry_run: false
  generate_script: true
  reports:
    json_file: "duplicates_report.json"
    csv_file: "duplicates_report.csv"
```

## Installation

### Prerequisites

- Python 3.7 or higher
- Minimum 512MB available RAM
- Write permissions in the working directory

### Method 1: Automatic Setup

```bash
git clone <repository-url>
cd Script.DupDetector
python setup.py --install
```

### Method 2: Manual Installation

```bash
# Install core requirements
pip install -r requirements.txt

# Install optional dependencies for enhanced features
pip install blake3 Pillow ImageHash pyacoustid python-Levenshtein

# For cloud storage support
pip install boto3 azure-storage-blob google-cloud-storage

# For GPU acceleration
pip install pyopencl numpy
```

### Method 3: System Package Manager (Linux)

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-yaml python3-pil python3-psutil python3-requests
pip3 install blake3 rich send2trash

# CentOS/RHEL/Fedora
sudo dnf install python3-pyyaml python3-pillow python3-psutil python3-requests
pip3 install blake3 rich send2trash
```

## Configuration Guide

### Configuration File Structure

The application supports both YAML and JSON configuration formats. The configuration is hierarchical and supports environment variable substitution.

#### Environment Variable Substitution

```yaml
notifications:
  email:
    username: "${SMTP_USERNAME}"
    password: "${SMTP_PASSWORD:default_password}"
```

#### Complete Configuration Example

```yaml
# Scan Settings
scan:
  root_directory: "/data"
  follow_symlinks: false
  exclude_patterns:
    - "*.tmp"
    - "*.log"
    - ".git/*"
    - "node_modules/*"
    - "__pycache__/*"
  include_patterns: []  # Empty = include all

# Performance Settings
performance:
  block_size: 65536  # 64KB
  mmap_threshold: 10485760  # 10MB
  max_workers: null  # null = auto-detect
  use_gpu: false
  chunk_size: 1000

# Hashing Configuration
hashing:
  algorithm: "blake3"  # blake3, sha256, sha1, md5
  use_perceptual: true
  use_fuzzy: true
  fuzzy_threshold: 0.85

# Output Settings
output:
  dry_run: false
  interactive: false
  verbose: false
  generate_script: true
  use_trash: true
  reports:
    json_file: "duplicates_report.json"
    csv_file: "duplicates_report.csv"
    html_file: "duplicates_report.html"

# Cache Settings
cache:
  enabled: true
  database_file: ".dup_cache.db"
  max_age_days: 30

# Logging Configuration
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  file: null  # null = console only
  console_colors: true

# Cloud Storage (optional)
cloud:
  enabled: false
  aws:
    bucket: "my-bucket"
    region: "us-east-1"
  azure:
    container: "my-container"
  gcs:
    bucket: "my-gcs-bucket"

# Notifications (optional)
notifications:
  email:
    enabled: false
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    username: "${SMTP_USERNAME}"
    password: "${SMTP_PASSWORD}"
    to_addresses:
      - "admin@example.com"
  webhook:
    enabled: false
    url: "${WEBHOOK_URL}"

# Security Settings
security:
  validate_paths: true
  max_path_length: 4096
  blocked_extensions:
    - ".exe"
    - ".bat"
    - ".cmd"
  safe_mode: false
```

## Command Line Options

```
usage: dup_finder_enhanced.py [-h] [-c CONFIG] [-r ROOT] [--dry-run] [-i] [-v] [--debug] [--jobs JOBS] [--use-gpu] [--no-perceptual] [--no-fuzzy] [--no-cache] [--aws-bucket AWS_BUCKET] [--azure-container AZURE_CONTAINER] [--gcs-bucket GCS_BUCKET]

Enhanced Duplicate File Finder

optional arguments:
  -h, --help            show this help message and exit
  -c CONFIG, --config CONFIG
                        Configuration file (YAML/JSON)
  -r ROOT, --root ROOT  Root directory to scan
  --dry-run             Show what would be done without making changes
  -i, --interactive     Interactive mode for file deletion
  -v, --verbose         Verbose logging output
  --debug               Debug logging output
  --jobs JOBS           Number of worker processes
  --use-gpu             Use GPU acceleration if available
  --no-perceptual       Disable perceptual hashing
  --no-fuzzy            Disable fuzzy matching
  --no-cache            Disable caching
  --aws-bucket AWS_BUCKET
                        AWS S3 bucket to scan
  --azure-container AZURE_CONTAINER
                        Azure container to scan
  --gcs-bucket GCS_BUCKET
                        Google Cloud Storage bucket to scan
```

## Testing

### Windows Testing

```cmd
# Run comprehensive Windows tests
test_windows.bat

# Manual testing
python setup.py --test --platform windows
```

### Linux/WSL Testing

```bash
# Make script executable and run
chmod +x test_linux.sh
./test_linux.sh

# Manual testing
python3 setup.py --test --platform linux
```

### Cross-Platform Testing

```bash
# Test both platforms (if available)
python setup.py --test --platform all
```

## Usage Examples

### Basic Duplicate Detection

```bash
# Scan Documents folder for duplicates
python dup_finder_enhanced.py --root ~/Documents --dry-run

# Scan with specific exclusions
python dup_finder_enhanced.py --root /data \
  --config config.yaml \
  --verbose
```

### Advanced Usage

```bash
# Use GPU acceleration with perceptual hashing
python dup_finder_enhanced.py \
  --root /media/photos \
  --use-gpu \
  --config photo_config.yaml

# Interactive mode with email notifications
python dup_finder_enhanced.py \
  --root /backup \
  --interactive \
  --config backup_config.yaml

# Cloud storage scanning
python dup_finder_enhanced.py \
  --aws-bucket my-backup-bucket \
  --config cloud_config.yaml \
  --dry-run
```

### Configuration Examples

#### Photo Deduplication

```yaml
scan:
  root_directory: "/media/photos"
  include_patterns:
    - "*.jpg"
    - "*.jpeg"
    - "*.png"
    - "*.gif"

hashing:
  use_perceptual: true
  use_fuzzy: false

performance:
  use_gpu: true
```

#### Large File Server

```yaml
scan:
  root_directory: "/srv/files"
  exclude_patterns:
    - "*.log"
    - "*/temp/*"

performance:
  max_workers: 8
  mmap_threshold: 1048576  # 1MB

cache:
  enabled: true
  max_age_days: 7

advanced:
  memory_limit_mb: 4096
```

## Troubleshooting

### Common Issues

#### 1. "Python not found"
```bash
# Windows
# Install from https://python.org or Microsoft Store

# Linux
sudo apt install python3 python3-pip

# macOS
brew install python3
```

#### 2. "Permission denied" errors
```bash
# Linux/macOS
chmod +x test_linux.sh
sudo chown -R $USER:$USER /path/to/scan

# Windows
# Run as Administrator or check folder permissions
```

#### 3. Memory issues with large files
```yaml
# Reduce memory usage in config.yaml
advanced:
  memory_limit_mb: 512
performance:
  max_workers: 2
  mmap_threshold: 5242880  # 5MB
```

#### 4. Cache database locked
```bash
# Remove cache and restart
rm .dup_cache.db
python dup_finder_enhanced.py --no-cache
```

### Performance Optimization

#### For Large Datasets
- Enable GPU acceleration if available
- Increase worker count on multi-core systems
- Use BLAKE3 for faster hashing
- Enable caching for repeated scans

#### For Limited Resources
- Reduce max_workers
- Lower memory_limit_mb
- Disable perceptual and fuzzy matching
- Use smaller mmap_threshold

### Debugging

#### Enable Debug Logging
```bash
python dup_finder_enhanced.py --debug --verbose
```

#### Check System Resources
```bash
python setup.py --detailed
```

#### Validate Configuration
```python
from enhanced_config import ConfigManager
cm = ConfigManager('config.yaml')
print(cm.get_config())
```

## Architecture

### Component Overview

```
dup_finder_enhanced.py     # Main application entry point
├── enhanced_config.py     # Configuration management
├── enhanced_logger.py     # Logging system
├── enhanced_core.py       # Core processing components
├── setup.py              # Dependency checker and installer
├── config.yaml           # Default configuration
├── requirements.txt      # Python dependencies
├── test_windows.bat      # Windows test suite
└── test_linux.sh         # Linux/WSL test suite
```

### Processing Pipeline

1. **Initialization**: Load configuration, setup logging, initialize components
2. **Dependency Check**: Verify and install missing dependencies
3. **File Discovery**: Scan local and cloud storage for files
4. **Processing**: Extract metadata, calculate hashes (with caching)
5. **Duplicate Detection**: Find exact, perceptual, and fuzzy duplicates
6. **Reporting**: Generate JSON, CSV, and HTML reports
7. **Action**: Delete files, generate scripts, or interactive selection
8. **Notification**: Send email/webhook notifications

### Key Components

- **ConfigManager**: Handles YAML/JSON configuration with environment variable substitution
- **LoggerManager**: Provides structured logging with rotation and colored output
- **CacheManager**: SQLite-based persistent caching for file metadata and hashes
- **HashManager**: Multiple hashing algorithms with automatic fallback
- **FileProcessor**: Efficient file I/O with memory mapping support
- **DuplicateFinderCore**: Main processing logic and duplicate detection algorithms
- **ReportGenerator**: Multi-format report generation
- **NotificationManager**: Email and webhook notification handling

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## Support

For issues, questions, or contributions:

1. Check the troubleshooting section above
2. Review existing issues in the repository
3. Create a new issue with detailed information
4. Include system information and error messages

## Changelog

### Version 2.0.0 (Enhanced)
- External configuration management
- Structured logging system
- Comprehensive dependency checking
- Cross-platform testing suite
- Enhanced error handling and recovery
- Memory-efficient processing
- Multiple report formats
- Cloud storage support
- Security enhancements
- Performance optimizations

### Version 1.0.0 (Original)
- Basic duplicate detection
- Single-file implementation
- Limited configuration options
- Basic reporting
