#!/usr/bin/env python3
"""
Temporary Directory Utilities for Enhanced Duplicate File Finder

Provides cross-platform temporary directory management with fallback options.
Ensures proper cleanup and consistent behavior across different platforms.
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import Optional, Union
import logging

logger = logging.getLogger(__name__)

class TempDirManager:
    """Manages temporary directories with cross-platform support and automatic cleanup."""
    
    def __init__(self, prefix: str = "dupfinder_", cleanup_on_exit: bool = True):
        """
        Initialize temporary directory manager.
        
        Args:
            prefix: Prefix for temporary directory names
            cleanup_on_exit: Whether to cleanup temp dirs on exit
        """
        self.prefix = prefix
        self.cleanup_on_exit = cleanup_on_exit
        self.temp_dirs = []
        
    def get_temp_dir(self, custom_path: Optional[Union[str, Path]] = None) -> Path:
        """
        Get a temporary directory with cross-platform fallback.
        
        Args:
            custom_path: Optional custom temporary directory path
            
        Returns:
            Path to temporary directory
        """
        if custom_path:
            temp_path = Path(custom_path)
            if temp_path.exists() and temp_path.is_dir():
                return temp_path
            else:
                logger.warning(f"Custom temp path {custom_path} not accessible, using system default")
        
        # Try preferred temporary directories based on platform
        preferred_paths = self._get_preferred_temp_paths()
        
        for temp_base in preferred_paths:
            try:
                if temp_base.exists() and temp_base.is_dir():
                    # Test write permissions
                    test_dir = temp_base / f"{self.prefix}test"
                    test_dir.mkdir(exist_ok=True)
                    test_dir.rmdir()
                    
                    # Create actual temp directory
                    temp_dir = temp_base / f"{self.prefix}{self._get_unique_id()}"
                    temp_dir.mkdir(parents=True, exist_ok=True)
                    
                    if self.cleanup_on_exit:
                        self.temp_dirs.append(temp_dir)
                    
                    logger.debug(f"Created temporary directory: {temp_dir}")
                    return temp_dir
                    
            except (PermissionError, OSError) as e:
                logger.debug(f"Cannot use temp path {temp_base}: {e}")
                continue
        
        # Fallback to system default
        temp_dir = Path(tempfile.mkdtemp(prefix=self.prefix))
        if self.cleanup_on_exit:
            self.temp_dirs.append(temp_dir)
        
        logger.debug(f"Using system default temporary directory: {temp_dir}")
        return temp_dir
    
    def _get_preferred_temp_paths(self) -> list[Path]:
        """Get preferred temporary directory paths based on platform."""
        preferred = []
        
        if os.name == 'nt':  # Windows
            # Prefer C:\temp over user-specific AppData
            preferred.extend([
                Path("C:/temp"),
                Path("C:/tmp"),
                Path(os.environ.get('TEMP', '')),
                Path(os.environ.get('TMP', ''))
            ])
        else:  # Unix-like (Linux, macOS, WSL)
            preferred.extend([
                Path("/tmp"),
                Path("/var/tmp"),
                Path(os.environ.get('TMPDIR', '/tmp')),
                Path(os.environ.get('TEMP', '/tmp')),
                Path(os.environ.get('TMP', '/tmp'))
            ])
        
        # Filter out empty paths and add system default
        preferred = [p for p in preferred if str(p).strip()]
        preferred.append(Path(tempfile.gettempdir()))
        
        return preferred
    
    def _get_unique_id(self) -> str:
        """Generate a unique identifier for temp directories."""
        import time
        import random
        return f"{int(time.time())}_{random.randint(1000, 9999)}"
    
    def create_temp_file(self, suffix: str = ".tmp", content: Optional[str] = None) -> Path:
        """
        Create a temporary file in the managed temp directory.
        
        Args:
            suffix: File extension
            content: Optional content to write to file
            
        Returns:
            Path to created temporary file
        """
        temp_dir = self.get_temp_dir()
        temp_file = temp_dir / f"file_{self._get_unique_id()}{suffix}"
        
        if content:
            temp_file.write_text(content, encoding='utf-8')
        else:
            temp_file.touch()
            
        return temp_file
    
    def cleanup(self):
        """Clean up all managed temporary directories."""
        for temp_dir in self.temp_dirs:
            try:
                if temp_dir.exists():
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    logger.debug(f"Cleaned up temporary directory: {temp_dir}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp directory {temp_dir}: {e}")
        
        self.temp_dirs.clear()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with cleanup."""
        self.cleanup()
    
    def __del__(self):
        """Destructor with cleanup."""
        if hasattr(self, 'cleanup_on_exit') and self.cleanup_on_exit:
            self.cleanup()


def get_cross_platform_temp_dir(prefix: str = "dupfinder_") -> Path:
    """
    Convenience function to get a cross-platform temporary directory.
    
    Args:
        prefix: Prefix for temporary directory name
        
    Returns:
        Path to temporary directory
    """
    manager = TempDirManager(prefix=prefix, cleanup_on_exit=False)
    return manager.get_temp_dir()


def get_cache_dir(app_name: str = "dupfinder") -> Path:
    """
    Get cross-platform cache directory for the application.
    
    Args:
        app_name: Application name for cache directory
        
    Returns:
        Path to cache directory
    """
    if os.name == 'nt':  # Windows
        # Use LOCALAPPDATA or fallback to user profile
        cache_base = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    else:  # Unix-like
        # Use XDG_CACHE_HOME or fallback to ~/.cache
        cache_base = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache'))
    
    cache_dir = cache_base / app_name
    
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir
    except (PermissionError, OSError) as e:
        logger.warning(f"Cannot create cache directory {cache_dir}, using temp: {e}")
        # Fallback to temp directory
        return get_cross_platform_temp_dir(f"{app_name}_cache_")


def get_config_dir(app_name: str = "dupfinder") -> Path:
    """
    Get cross-platform configuration directory for the application.
    
    Args:
        app_name: Application name for config directory
        
    Returns:
        Path to configuration directory
    """
    if os.name == 'nt':  # Windows
        # Use APPDATA or fallback to user profile
        config_base = Path(os.environ.get('APPDATA', Path.home() / 'AppData' / 'Roaming'))
    else:  # Unix-like
        # Use XDG_CONFIG_HOME or fallback to ~/.config
        config_base = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
    
    config_dir = config_base / app_name
    
    try:
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    except (PermissionError, OSError) as e:
        logger.warning(f"Cannot create config directory {config_dir}: {e}")
        # Return the directory path anyway - calling code can handle the error
        return config_dir
