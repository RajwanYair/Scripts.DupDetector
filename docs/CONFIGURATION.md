# Configuration Guide

This document provides comprehensive configuration options for the Duplicate File Finder.

## Configuration File Formats

The application supports both YAML and JSON configuration formats:
- `config/config.yaml` - Primary YAML configuration (recommended)
- `config/config.json` - Alternative JSON configuration

## Environment Variable Substitution

Configuration values support environment variable substitution using the syntax `${VARIABLE_NAME}` or `${VARIABLE_NAME:default_value}`.

```yaml
notifications:
  email:
    username: "${SMTP_USERNAME}"
    password: "${SMTP_PASSWORD:default_password}"
```

## Complete Configuration Reference

### Scan Settings

```yaml
scan:
  root_directory: "/path/to/scan"        # Directory to scan
  follow_symlinks: false                # Whether to follow symbolic links
  exclude_patterns:                     # Patterns to exclude
    - "*.tmp"
    - "*.log" 
    - ".git/*"
    - "node_modules/*"
    - "__pycache__/*"
  include_patterns: []                  # Patterns to include (empty = all)
```

### Performance Settings

```yaml
performance:
  block_size: 65536                     # File read block size (64KB)
  mmap_threshold: 10485760             # Memory mapping threshold (10MB)
  max_workers: null                     # Worker processes (null = auto-detect)
  use_gpu: false                       # Enable GPU acceleration
  chunk_size: 1000                     # Files to process per batch
```

### Hashing Configuration

```yaml
hashing:
  algorithm: "blake3"                   # blake3, sha256, sha1, md5
  use_perceptual: true                 # Enable perceptual hashing
  use_fuzzy: true                      # Enable fuzzy matching
  fuzzy_threshold: 0.85                # Fuzzy match threshold (0.0-1.0)
  image_hash_size: 8                   # Perceptual hash size for images
  audio_fingerprint: true              # Enable audio fingerprinting
```

### Output Settings

```yaml
output:
  dry_run: false                       # Preview mode (no changes)
  interactive: false                   # Interactive deletion mode
  verbose: false                       # Verbose output
  generate_script: true                # Generate removal script
  use_trash: true                      # Move to trash instead of delete
  reports:
    json_file: "duplicates_report.json"
    csv_file: "duplicates_report.csv"
    html_file: "duplicates_report.html"
    detailed: true                     # Include detailed metadata
  removal_script:
    filename: null                     # Auto-generate based on OS
    backup_before_delete: true         # Backup files before deletion
```

### Cache Settings

```yaml
cache:
  enabled: true                        # Enable persistent caching
  database_file: ".dup_cache.db"      # SQLite cache database file
  max_age_days: 30                     # Maximum cache entry age
  vacuum_on_startup: false            # Vacuum database on startup
```

### Logging Configuration

```yaml
logging:
  level: "INFO"                        # DEBUG, INFO, WARNING, ERROR, CRITICAL
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: null                          # Log file (null = console only)
  max_file_size: 10485760             # Maximum log file size (10MB)
  backup_count: 5                     # Number of backup log files
  console_colors: true                # Enable colored console output
```

### Cloud Storage Settings

```yaml
cloud:
  enabled: false                      # Enable cloud storage scanning
  aws:
    bucket: "my-bucket"               # S3 bucket name
    prefix: ""                        # Key prefix filter
    region: "us-east-1"              # AWS region
    # Credentials via environment variables:
    # AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY
  azure:
    container: "my-container"         # Blob container name
    prefix: ""                        # Blob prefix filter
    # Connection string via AZURE_STORAGE_CONNECTION_STRING
  gcs:
    bucket: "my-gcs-bucket"          # GCS bucket name
    prefix: ""                        # Object prefix filter
    credentials_path: null            # Service account JSON file path
```

### Notification Settings

```yaml
notifications:
  email:
    enabled: false                    # Enable email notifications
    smtp_server: "smtp.gmail.com"    # SMTP server
    smtp_port: 587                   # SMTP port
    use_tls: true                    # Use TLS encryption
    username: "${SMTP_USERNAME}"     # SMTP username (env var)
    password: "${SMTP_PASSWORD}"     # SMTP password (env var)
    to_addresses:                    # Recipient email addresses
      - "admin@example.com"
    from_address: "dupfinder@localhost"
    subject_prefix: "[DupFinder]"    # Email subject prefix
  webhook:
    enabled: false                   # Enable webhook notifications
    url: "${WEBHOOK_URL}"           # Webhook URL (env var)
    timeout: 30                     # Request timeout (seconds)
    retry_count: 3                  # Number of retry attempts
```

### Advanced Settings

```yaml
advanced:
  memory_limit_mb: 1024              # Maximum memory usage (MB)
  progress_update_interval: 100      # Progress update frequency
  parallel_io: true                 # Enable parallel I/O operations
  parallel_cpu: true                # Enable parallel CPU operations
  checksum_verification: true       # Verify checksums
  metadata_extraction: true         # Extract file metadata
  symlink_handling: "skip"          # skip, follow, report
```

### Security Settings

```yaml
security:
  validate_paths: true               # Enable path validation
  max_path_length: 4096             # Maximum file path length
  allowed_extensions: []            # Allowed file extensions (empty = all)
  blocked_extensions:               # Blocked file extensions
    - ".exe"
    - ".bat"
    - ".cmd"
    - ".scr"
  safe_mode: false                  # Enable safe mode (read-only)
```

## Configuration Examples

### Photo Deduplication

```yaml
scan:
  root_directory: "/media/photos"
  include_patterns:
    - "*.jpg"
    - "*.jpeg"
    - "*.png"
    - "*.gif"
    - "*.bmp"
    - "*.tiff"

hashing:
  algorithm: "blake3"
  use_perceptual: true
  use_fuzzy: false

performance:
  use_gpu: true
  max_workers: 4

output:
  reports:
    html_file: "photo_duplicates.html"
```

### Large File Server

```yaml
scan:
  root_directory: "/srv/files"
  exclude_patterns:
    - "*.log"
    - "*/temp/*"
    - "*/cache/*"

performance:
  max_workers: 8
  mmap_threshold: 1048576  # 1MB

cache:
  enabled: true
  max_age_days: 7

advanced:
  memory_limit_mb: 4096
  
hashing:
  algorithm: "blake3"
  use_perceptual: false
  use_fuzzy: false
```

### Cloud Backup Audit

```yaml
cloud:
  enabled: true
  aws:
    bucket: "backup-bucket"
    region: "us-west-2"

output:
  dry_run: true
  reports:
    detailed: true

notifications:
  email:
    enabled: true
    to_addresses:
      - "admin@company.com"

security:
  safe_mode: true
```

### High-Security Environment

```yaml
security:
  validate_paths: true
  max_path_length: 1024
  blocked_extensions:
    - ".exe"
    - ".bat"
    - ".cmd"
    - ".scr"
    - ".ps1"
  safe_mode: true

output:
  dry_run: true
  use_trash: false

logging:
  level: "DEBUG"
  file: "audit.log"

advanced:
  checksum_verification: true
  metadata_extraction: true
```

## Command Line Overrides

Command line arguments override configuration file settings:

```bash
# Override root directory
python duplicate_finder.py --root /different/path

# Override dry run setting
python duplicate_finder.py --dry-run

# Override logging level
python duplicate_finder.py --verbose --debug

# Override worker count
python duplicate_finder.py --jobs 8

# Override GPU usage
python duplicate_finder.py --use-gpu

# Disable features
python duplicate_finder.py --no-perceptual --no-fuzzy --no-cache
```

## Environment Variables

Key environment variables used by the application:

### Authentication
- `AWS_ACCESS_KEY_ID` - AWS access key
- `AWS_SECRET_ACCESS_KEY` - AWS secret key
- `AZURE_STORAGE_CONNECTION_STRING` - Azure storage connection string
- `GOOGLE_APPLICATION_CREDENTIALS` - GCS service account JSON file path
- `SMTP_USERNAME` - Email SMTP username
- `SMTP_PASSWORD` - Email SMTP password
- `WEBHOOK_URL` - Webhook notification URL

### System Settings
- `FORCE_COLOR` - Force colored output on Windows
- `TEMP` / `TMP` - Temporary directory location

## Validation

The application validates configuration settings on startup:

- **Path existence**: Verifies scan directories exist
- **Value ranges**: Ensures numeric values are within valid ranges
- **Format validation**: Checks email addresses, URLs, etc.
- **Permission checks**: Verifies read/write permissions
- **Dependency checks**: Warns about missing optional features

## Best Practices

1. **Use YAML format** for better readability and comments
2. **Store credentials in environment variables** rather than config files
3. **Start with safe mode** when scanning new directories
4. **Use appropriate exclusion patterns** to avoid system files
5. **Configure memory limits** based on available system resources
6. **Enable caching** for frequently scanned directories
7. **Use dry-run mode** before making any changes
8. **Configure notifications** for long-running operations
