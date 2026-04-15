# API Documentation

This document provides detailed API documentation for the Duplicate File Finder components.

## Core Classes

### DuplicateFinder

Main application class that orchestrates the duplicate finding process.

```python
from src.dup_finder_enhanced import DuplicateFinder

finder = DuplicateFinder(config_path="config/config.yaml")
result = finder.run()
```

#### Methods

##### `__init__(config_path: Optional[str] = None)`
Initialize the duplicate finder with configuration.

**Parameters:**
- `config_path`: Path to configuration file (YAML/JSON)

##### `run() -> int`
Main execution method that runs the complete duplicate finding process.

**Returns:**
- `0`: Success
- `1`: Error occurred

##### `validate_configuration() -> bool`
Validate the current configuration settings.

**Returns:**
- `True`: Configuration is valid
- `False`: Configuration has errors

##### `scan_files() -> List[Tuple[str, Path]]`
Scan for files to process based on configuration.

**Returns:**
- List of tuples containing (source_type, file_path)

##### `process_files(files: List[Tuple[str, Union[str, Path]]]) -> List[Dict]`
Process files to extract metadata and hashes.

**Parameters:**
- `files`: List of file entries to process

**Returns:**
- List of file metadata dictionaries

##### `find_duplicates(file_results: List[Dict]) -> Dict[str, List[List[Dict]]]`
Find duplicate files using various methods.

**Parameters:**
- `file_results`: List of processed file metadata

**Returns:**
- Dictionary with duplicate groups by type (exact, perceptual, fuzzy)

### ConfigManager

Handles configuration loading and validation.

```python
from src.enhanced_config import ConfigManager

config_manager = ConfigManager("config/config.yaml")
config = config_manager.get_config()
```

#### Methods

##### `__init__(config_path: Optional[str] = None)`
Initialize configuration manager.

**Parameters:**
- `config_path`: Path to configuration file

##### `get_config() -> Dict[str, Any]`
Get the current configuration dictionary.

**Returns:**
- Complete configuration dictionary

##### `get(key: str, default: Any = None) -> Any`
Get a configuration value using dot notation.

**Parameters:**
- `key`: Configuration key in dot notation (e.g., "scan.root_directory")
- `default`: Default value if key not found

**Returns:**
- Configuration value or default

##### `set(key: str, value: Any)`
Set a configuration value using dot notation.

**Parameters:**
- `key`: Configuration key in dot notation
- `value`: Value to set

##### `save(path: Optional[str] = None)`
Save configuration to file.

**Parameters:**
- `path`: File path to save to (defaults to original path)

### LoggerManager

Provides structured logging with multiple levels and outputs.

```python
from src.enhanced_logger import LoggerManager

logger_manager = LoggerManager({"level": "INFO", "console_colors": True})
logger = logger_manager.get_logger("MyApp")
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize logger manager with configuration.

**Parameters:**
- `config`: Logging configuration dictionary

##### `get_logger(name: str) -> logging.Logger`
Get a logger instance for the given name.

**Parameters:**
- `name`: Logger name

**Returns:**
- Configured logger instance

##### `configure(new_config: Dict[str, Any])`
Reconfigure logging with new settings.

**Parameters:**
- `new_config`: New logging configuration

##### `set_level(level: str)`
Set the logging level for all loggers.

**Parameters:**
- `level`: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

### CacheManager

Manages persistent caching of file metadata and hashes.

```python
from src.enhanced_core import CacheManager

cache_manager = CacheManager({"enabled": True, "database_file": "cache.db"})
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize cache manager.

**Parameters:**
- `config`: Cache configuration dictionary

##### `get_cached_result(file_path: str, size: int, mtime: float) -> Optional[Tuple[int, str, str]]`
Get cached fingerprint and hash for a file.

**Parameters:**
- `file_path`: File path
- `size`: File size in bytes
- `mtime`: File modification time

**Returns:**
- Tuple of (fingerprint, hash, algorithm) or None if not cached

##### `cache_result(file_path: str, size: int, mtime: float, fingerprint: int, hash_value: str, algorithm: str)`
Cache the fingerprint and hash for a file.

**Parameters:**
- `file_path`: File path
- `size`: File size in bytes
- `mtime`: File modification time
- `fingerprint`: File fingerprint
- `hash_value`: File hash value
- `algorithm`: Hash algorithm used

##### `get_cache_stats() -> Dict[str, Any]`
Get cache statistics.

**Returns:**
- Dictionary with cache statistics

##### `close()`
Close the cache database connection.

### HashManager

Manages different hashing algorithms and methods.

```python
from src.enhanced_core import HashManager

hash_manager = HashManager({"algorithm": "blake3"})
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize hash manager.

**Parameters:**
- `config`: Hashing configuration dictionary

##### `hash_data(data: bytes) -> str`
Hash the given data.

**Parameters:**
- `data`: Data to hash

**Returns:**
- Hexadecimal hash string

##### `hash_file(file_path: Union[str, Path], block_size: int = 65536) -> str`
Hash a file efficiently.

**Parameters:**
- `file_path`: Path to file
- `block_size`: Block size for reading

**Returns:**
- Hexadecimal hash string

##### `fingerprint_data(data: bytes) -> int`
Generate a fast fingerprint for data.

**Parameters:**
- `data`: Data to fingerprint

**Returns:**
- 64-bit integer fingerprint

### FileProcessor

Handles file I/O and processing.

```python
from src.enhanced_core import FileProcessor

file_processor = FileProcessor({"block_size": 65536, "max_workers": 4})
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize file processor.

**Parameters:**
- `config`: Performance configuration dictionary

##### `read_file_data(file_path: Union[str, Path]) -> bytes`
Read file data efficiently.

**Parameters:**
- `file_path`: Path to file

**Returns:**
- File data as bytes

##### `get_file_metadata(file_path: Union[str, Path]) -> Dict[str, Any]`
Get file metadata.

**Parameters:**
- `file_path`: Path to file

**Returns:**
- Dictionary with file metadata

### ReportGenerator

Generates various output reports.

```python
from src.enhanced_core import ReportGenerator

report_generator = ReportGenerator({"reports": {"json_file": "report.json"}})
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize report generator.

**Parameters:**
- `config`: Output configuration dictionary

##### `generate_reports(duplicate_groups: Dict[str, List[List[Dict]]], stats: Any) -> Dict[str, str]`
Generate all configured report formats.

**Parameters:**
- `duplicate_groups`: Dictionary of duplicate groups by type
- `stats`: Processing statistics object

**Returns:**
- Dictionary mapping report type to file path

### NotificationManager

Manages email and webhook notifications.

```python
from src.enhanced_core import NotificationManager

notification_manager = NotificationManager({"email": {"enabled": True}})
```

#### Methods

##### `__init__(config: Dict[str, Any])`
Initialize notification manager.

**Parameters:**
- `config`: Notification configuration dictionary

##### `send_notifications(duplicate_groups: Dict, stats: Any, report_paths: Dict)`
Send all configured notifications.

**Parameters:**
- `duplicate_groups`: Dictionary of duplicate groups
- `stats`: Processing statistics
- `report_paths`: Dictionary of generated report paths

## Data Structures

### File Metadata Dictionary

File metadata returned by processing functions:

```python
{
    "path": "/path/to/file.txt",           # File path
    "size": 1024,                          # File size in bytes
    "mtime": 1633024800.0,                 # Modification time (Unix timestamp)
    "ctime": 1633024800.0,                 # Creation time (Unix timestamp)
    "is_symlink": False,                   # Whether file is a symbolic link
    "extension": ".txt",                   # File extension
    "fingerprint": 123456789,              # Fast fingerprint (64-bit int)
    "hash": "abc123...",                   # Cryptographic hash (hex string)
    "algorithm": "blake3",                 # Hash algorithm used
    "cached": False,                       # Whether result was from cache
    "image_hash": "abc123...",             # Perceptual image hash (optional)
    "audio_hash": "def456..."              # Audio fingerprint (optional)
}
```

### Duplicate Groups Structure

Duplicate groups returned by `find_duplicates()`:

```python
{
    "exact": [                             # Exact duplicates (same hash)
        [                                  # Group 1
            {...},                         # File metadata dict
            {...}                          # File metadata dict
        ],
        [                                  # Group 2
            {...},
            {...},
            {...}
        ]
    ],
    "perceptual": [                        # Perceptual duplicates
        [...]
    ],
    "fuzzy": [                            # Fuzzy duplicates
        [...]
    ]
}
```

### Processing Statistics

Statistics object structure:

```python
class ProcessingStats:
    files_scanned: int = 0                 # Total files found
    files_processed: int = 0               # Files successfully processed
    files_skipped: int = 0                 # Files skipped (patterns, errors)
    files_errored: int = 0                 # Files with processing errors
    duplicate_groups: int = 0              # Number of duplicate groups found
    total_duplicates: int = 0              # Total duplicate files
    bytes_processed: int = 0               # Total bytes processed
    time_elapsed: float = 0.0              # Processing time in seconds
    memory_used: float = 0.0               # Peak memory usage in bytes
```

## Error Handling

### Exception Types

The application defines custom exception types:

- `ConfigurationError`: Configuration validation errors
- `ProcessingError`: File processing errors
- `CacheError`: Cache database errors
- `HashingError`: Hash calculation errors

### Error Context Manager

Use the error context manager for proper error handling:

```python
with finder._error_context("Operation description"):
    # Code that might raise exceptions
    result = some_operation()
```

## Usage Examples

### Basic API Usage

```python
from src.dup_finder_enhanced import DuplicateFinder

# Initialize with custom config
finder = DuplicateFinder("config/my_config.yaml")

# Validate configuration
if not finder.validate_configuration():
    print("Configuration is invalid")
    exit(1)

# Run duplicate finding
exit_code = finder.run()
```

### Custom Processing Pipeline

```python
from src.enhanced_core import *

# Initialize components
config = {"scan": {"root_directory": "/data"}}
cache_manager = CacheManager(config.get("cache", {}))
hash_manager = HashManager(config.get("hashing", {}))
file_processor = FileProcessor(config.get("performance", {}))

# Create core processor
core = DuplicateFinderCore(config, cache_manager, hash_manager, file_processor, logger)

# Process files manually
files = [("local", "/path/to/file1.txt"), ("local", "/path/to/file2.txt")]
results = []

for file_entry in files:
    result = core.process_file(file_entry)
    if result:
        results.append(result)

# Find duplicates
duplicates = core.find_exact_duplicates(results)
```

### Configuration Management

```python
from src.enhanced_config import ConfigManager

# Load configuration
config_manager = ConfigManager("config/config.yaml")

# Access configuration values
root_dir = config_manager.get("scan.root_directory")
workers = config_manager.get("performance.max_workers", 4)

# Modify configuration
config_manager.set("output.dry_run", True)
config_manager.set("logging.level", "DEBUG")

# Save modified configuration
config_manager.save("config/modified_config.yaml")
```

### Custom Logging Setup

```python
from src.enhanced_logger import LoggerManager

# Configure logging
log_config = {
    "level": "INFO",
    "file": "app.log",
    "console_colors": True,
    "max_file_size": 10485760,  # 10MB
    "backup_count": 5
}

logger_manager = LoggerManager(log_config)
logger = logger_manager.get_logger("MyApp")

# Use logger
logger.info("Application started")
logger.warning("This is a warning")
logger.error("An error occurred")
```

## Integration

### As a Library

The duplicate finder can be used as a library in other Python applications:

```python
import sys
sys.path.append("path/to/duplicate-finder/src")

from dup_finder_enhanced import DuplicateFinder

def find_duplicates_in_directory(directory_path):
    config = {
        "scan": {"root_directory": directory_path},
        "output": {"dry_run": True}
    }
    
    finder = DuplicateFinder()
    finder.config.update(config)
    
    files = finder.scan_files()
    results = finder.process_files(files)
    duplicates = finder.find_duplicates(results)
    
    return duplicates
```

### Command Line Interface

The application can be extended with additional command line options:

```python
def create_argument_parser():
    parser = argparse.ArgumentParser()
    # Add custom arguments
    parser.add_argument('--custom-option', help='Custom option')
    return parser

def main():
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # Process custom arguments
    if args.custom_option:
        # Handle custom option
        pass
    
    # Continue with normal processing
    finder = DuplicateFinder()
    return finder.run()
```
