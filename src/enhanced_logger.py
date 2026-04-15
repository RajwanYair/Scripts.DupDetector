"""
Enhanced Logger Manager

Provides structured logging with multiple levels, file rotation, and colored output.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import platform

class ColoredFormatter(logging.Formatter):
    """Colored log formatter for console output"""
    
    # Color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def __init__(self, fmt=None, use_colors=True):
        super().__init__(fmt)
        self.use_colors = use_colors and self._supports_color()
    
    def _supports_color(self) -> bool:
        """Check if the terminal supports color output"""
        # Windows check
        if platform.system() == 'Windows':
            try:
                import colorama
                return True
            except ImportError:
                return False
        
        # Unix-like systems
        return hasattr(sys.stderr, 'isatty') and sys.stderr.isatty()
    
    def format(self, record):
        if self.use_colors and record.levelname in self.COLORS:
            # Add color to the level name
            colored_level = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
            # Create a copy of the record to avoid modifying the original
            record = logging.makeLogRecord(record.__dict__)
            record.levelname = colored_level
        
        return super().format(record)

class LoggerManager:
    """Manages logging configuration and logger instances"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.loggers = {}
        self._configure_logging()
    
    def _configure_logging(self):
        """Configure logging based on configuration"""
        # Get logging configuration
        level = self.config.get('level', 'INFO').upper()
        log_format = self.config.get('format', 
                                   '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        log_file = self.config.get('file')
        console_colors = self.config.get('console_colors', True)
        
        # Convert string level to logging level
        numeric_level = getattr(logging, level, logging.INFO)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(numeric_level)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(numeric_level)
        
        if console_colors:
            console_formatter = ColoredFormatter(log_format)
        else:
            console_formatter = logging.Formatter(log_format)
        
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
        
        # File handler (if configured)
        if log_file:
            self._setup_file_handler(root_logger, log_file, log_format, numeric_level)
        
        # Prevent duplicate logs from propagating to parent loggers
        root_logger.propagate = False
    
    def _setup_file_handler(self, logger, log_file: str, log_format: str, level):
        """Setup rotating file handler"""
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        max_bytes = self.config.get('max_file_size', 10 * 1024 * 1024)  # 10MB
        backup_count = self.config.get('backup_count', 5)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(log_format)
        file_handler.setFormatter(file_formatter)
        
        logger.addHandler(file_handler)
    
    def get_logger(self, name: str) -> logging.Logger:
        """Get a logger instance for the given name"""
        if name not in self.loggers:
            logger = logging.getLogger(name)
            self.loggers[name] = logger
        
        return self.loggers[name]
    
    def configure(self, new_config: Dict[str, Any]):
        """Reconfigure logging with new settings"""
        self.config.update(new_config)
        self._configure_logging()
    
    def set_level(self, level: str):
        """Set the logging level for all loggers"""
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        
        root_logger = logging.getLogger()
        root_logger.setLevel(numeric_level)
        
        for handler in root_logger.handlers:
            handler.setLevel(numeric_level)
    
    def add_file_handler(self, filename: str, level: str = 'INFO'):
        """Add an additional file handler"""
        log_format = self.config.get('format', 
                                   '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        
        root_logger = logging.getLogger()
        self._setup_file_handler(root_logger, filename, log_format, numeric_level)
    
    def remove_console_output(self):
        """Remove console output (useful for background operations)"""
        root_logger = logging.getLogger()
        
        # Remove console handlers
        handlers_to_remove = [h for h in root_logger.handlers 
                            if isinstance(h, logging.StreamHandler) 
                            and h.stream in (sys.stdout, sys.stderr)]
        
        for handler in handlers_to_remove:
            root_logger.removeHandler(handler)
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get logging statistics"""
        root_logger = logging.getLogger()
        
        stats = {
            'level': logging.getLevelName(root_logger.level),
            'handlers': [],
            'effective_level': logging.getLevelName(root_logger.getEffectiveLevel())
        }
        
        for handler in root_logger.handlers:
            handler_info = {
                'type': type(handler).__name__,
                'level': logging.getLevelName(handler.level)
            }
            
            if isinstance(handler, logging.FileHandler):
                handler_info['file'] = handler.baseFilename
                
            if isinstance(handler, logging.handlers.RotatingFileHandler):
                handler_info['max_bytes'] = handler.maxBytes
                handler_info['backup_count'] = handler.backupCount
            
            stats['handlers'].append(handler_info)
        
        return stats
