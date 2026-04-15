"""
Shared GUI Utilities
Universal Project Enhancement Framework v11.0.0

This module contains shared utilities and methods used by both
Tkinter desktop GUI and FastAPI web GUI to ensure feature parity
and consistent behavior across interfaces.

Follows DRY (Don't Repeat Yourself) principle by centralizing
common GUI logic.
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

# Setup logging
logger = logging.getLogger(__name__)


class ConfigurationManager:
    """
    Shared configuration management for both GUI interfaces.
    Handles loading, saving, and validating YAML configurations.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager."""
        self.config_path = config_path or Path("config/config.yaml")
        self.config = {}
        self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f) or {}
                logger.info(f"Configuration loaded from {self.config_path}")
                return self.config
            else:
                logger.warning(f"Configuration file not found: {self.config_path}")
                self.config = self._get_default_config()
                return self.config
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            self.config = self._get_default_config()
            return self.config
    
    def save_config(self, config: Dict[str, Any] = None) -> bool:
        """Save configuration to YAML file."""
        try:
            config_to_save = config if config is not None else self.config
            
            # Ensure parent directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_to_save, f, default_flow_style=False, sort_keys=False)
            
            self.config = config_to_save
            logger.info(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return False
    
    def validate_config(self) -> Tuple[bool, List[str]]:
        """Validate configuration structure and values."""
        errors = []
        
        # Required fields validation
        required_fields = {
            'scanning': dict,
            'performance': dict,
            'logging': dict,
        }
        
        for field, field_type in required_fields.items():
            if field not in self.config:
                errors.append(f"Missing required field: {field}")
            elif not isinstance(self.config[field], field_type):
                errors.append(f"Invalid type for {field}: expected {field_type.__name__}")
        
        # Validate specific fields
        if 'performance' in self.config:
            perf = self.config['performance']
            if 'threads' in perf and not isinstance(perf['threads'], int):
                errors.append("performance.threads must be an integer")
            if 'memory_limit_mb' in perf and not isinstance(perf['memory_limit_mb'], int):
                errors.append("performance.memory_limit_mb must be an integer")
        
        return len(errors) == 0, errors
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'scanning': {
                'root_dirs': [],
                'min_size': 0,
                'max_size': None,
                'hash_algorithm': 'sha256',
                'perceptual_hashing': False,
                'fuzzy_matching': False,
            },
            'performance': {
                'threads': 4,
                'memory_limit_mb': 1024,
                'timeout_seconds': 300,
            },
            'logging': {
                'level': 'INFO',
                'file_logging': True,
                'log_dir': 'logs',
            },
            'gui': {
                'theme': 'default',
                'window_size': [1024, 768],
                'font_size': 12,
            },
            'output': {
                'formats': ['json', 'csv', 'html'],
                'output_dir': 'output',
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value by dot-notation key."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        return True


class ScanProgressTracker:
    """
    Shared progress tracking for scan operations.
    Can be adapted for both Tkinter progress bars and web real-time updates.
    """
    
    def __init__(self):
        """Initialize progress tracker."""
        self.total_files = 0
        self.processed_files = 0
        self.current_file = ""
        self.start_time = None
        self.status = "idle"
        self.duplicates_found = 0
        self.errors = []
    
    def start(self, total_files: int):
        """Start tracking progress."""
        self.total_files = total_files
        self.processed_files = 0
        self.start_time = datetime.now()
        self.status = "scanning"
        self.duplicates_found = 0
        self.errors = []
    
    def update(self, files_processed: int = 1, current_file: str = ""):
        """Update progress."""
        self.processed_files += files_processed
        self.current_file = current_file
    
    def add_duplicate(self):
        """Increment duplicate count."""
        self.duplicates_found += 1
    
    def add_error(self, error: str):
        """Add error to list."""
        self.errors.append(error)
    
    def complete(self):
        """Mark scanning as complete."""
        self.status = "completed"
    
    def get_progress_percentage(self) -> float:
        """Get progress as percentage."""
        if self.total_files == 0:
            return 0.0
        return (self.processed_files / self.total_files) * 100
    
    def get_elapsed_time(self) -> str:
        """Get elapsed time as formatted string."""
        if self.start_time is None:
            return "00:00:00"
        
        elapsed = datetime.now() - self.start_time
        hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def get_status_dict(self) -> Dict[str, Any]:
        """Get current status as dictionary."""
        return {
            'status': self.status,
            'total_files': self.total_files,
            'processed_files': self.processed_files,
            'current_file': self.current_file,
            'progress_percentage': self.get_progress_percentage(),
            'elapsed_time': self.get_elapsed_time(),
            'duplicates_found': self.duplicates_found,
            'errors_count': len(self.errors)
        }


class ResultsFormatter:
    """
    Shared results formatting for both GUI interfaces.
    Formats scan results for display in tables, lists, or exports.
    """
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    @staticmethod
    def format_timestamp(timestamp: float) -> str:
        """Format timestamp as readable date/time."""
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def format_duplicate_groups(duplicates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format duplicate groups for display."""
        formatted = []
        
        for idx, group in enumerate(duplicates, 1):
            formatted.append({
                'group_id': idx,
                'hash': group.get('hash', 'N/A'),
                'file_count': len(group.get('files', [])),
                'total_size': ResultsFormatter.format_file_size(
                    sum(f.get('size', 0) for f in group.get('files', []))
                ),
                'files': group.get('files', [])
            })
        
        return formatted
    
    @staticmethod
    def export_to_yaml(data: Dict[str, Any], output_path: Path) -> bool:
        """Export results to YAML file."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, default_flow_style=False, sort_keys=False)
            return True
        except Exception as e:
            logger.error(f"Error exporting to YAML: {e}")
            return False


class FileOperations:
    """
    Shared file operations for both GUI interfaces.
    Handles safe file operations like deletion, moving, etc.
    """
    
    @staticmethod
    def safe_delete_file(file_path: Path) -> Tuple[bool, str]:
        """Safely delete a file (send to trash if possible)."""
        try:
            # Try to use send2trash if available
            try:
                from send2trash import send2trash
                send2trash(str(file_path))
                return True, f"Moved to trash: {file_path.name}"
            except ImportError:
                # Fallback to permanent deletion
                file_path.unlink()
                return True, f"Permanently deleted: {file_path.name}"
        except Exception as e:
            return False, f"Error deleting {file_path.name}: {str(e)}"
    
    @staticmethod
    def move_file(source: Path, destination: Path) -> Tuple[bool, str]:
        """Move a file to a new location."""
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            source.rename(destination)
            return True, f"Moved {source.name} to {destination}"
        except Exception as e:
            return False, f"Error moving {source.name}: {str(e)}"
    
    @staticmethod
    def get_file_info(file_path: Path) -> Dict[str, Any]:
        """Get detailed file information."""
        try:
            stat = file_path.stat()
            return {
                'path': str(file_path),
                'name': file_path.name,
                'size': stat.st_size,
                'size_formatted': ResultsFormatter.format_file_size(stat.st_size),
                'modified': ResultsFormatter.format_timestamp(stat.st_mtime),
                'created': ResultsFormatter.format_timestamp(stat.st_ctime),
                'extension': file_path.suffix,
            }
        except Exception as e:
            logger.error(f"Error getting file info for {file_path}: {e}")
            return {}


# Global instances for easy access
_config_manager = None
_progress_tracker = None

def get_config_manager() -> ConfigurationManager:
    """Get global configuration manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigurationManager()
    return _config_manager

def get_progress_tracker() -> ScanProgressTracker:
    """Get global progress tracker instance."""
    global _progress_tracker
    if _progress_tracker is None:
        _progress_tracker = ScanProgressTracker()
    return _progress_tracker
