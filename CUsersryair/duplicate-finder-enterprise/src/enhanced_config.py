"""
Enhanced Configuration Manager

Handles loading and validation of configuration files with environment variable
substitution and schema validation.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union
import re

class ConfigManager:
    """Manages configuration loading and validation"""
    
    DEFAULT_CONFIG = {
        'scan': {
            'root_directory': '.',
            'follow_symlinks': False,
            'exclude_patterns': [
                '*.tmp', '*.log', '.git/*', 'node_modules/*', 
                '__pycache__/*', '*.pyc', '*.pyo'
            ],
            'include_patterns': []
        },
        'performance': {
            'block_size': 65536,
            'mmap_threshold': 10485760,
            'max_workers': None,
            'use_gpu': False,
            'chunk_size': 1000
        },
        'hashing': {
            'algorithm': 'blake3',
            'use_perceptual': True,
            'use_fuzzy': True,
            'fuzzy_threshold': 0.85
        },
        'output': {
            'dry_run': False,
            'interactive': False,
            'verbose': False,
            'generate_script': True,
            'use_trash': True,
            'reports': {
                'json_file': 'duplicates_report.json',
                'csv_file': 'duplicates_report.csv',
                'html_file': 'duplicates_report.html'
            }
        },
        'cache': {
            'enabled': True,
            'location': None,  # Will use cross-platform cache directory
            'database_file': 'dup_cache.db',
            'max_age_days': 30,
            'max_size': 104857600,  # 100 MB
            'compression': True
        },
        'logging': {
            'level': 'INFO',
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            'file': None  # Will use cross-platform temp/cache directory
        },
        'temp': {
            'directory': None,  # Will use cross-platform temp directory
            'cleanup_on_exit': True,
            'prefix': 'dupfinder_'
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.config = self._load_config()
        self.logger = logging.getLogger(__name__)
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or use defaults"""
        config = self.DEFAULT_CONFIG.copy()
        
        if self.config_path:
            config_file = Path(self.config_path)
            if config_file.exists():
                try:
                    file_config = self._load_config_file(config_file)
                    config = self._merge_configs(config, file_config)
                except Exception as e:
                    print(f"Warning: Failed to load config file {config_file}: {e}")
            else:
                print(f"Warning: Config file {config_file} not found, using defaults")
        
        # Apply environment variable substitutions
        config = self._substitute_env_vars(config)
        
        # Validate configuration
        self._validate_config(config)
        
        return config
    
    def _load_config_file(self, config_file: Path) -> Dict[str, Any]:
        """Load configuration from YAML or JSON file"""
        content = config_file.read_text(encoding='utf-8')
        
        if config_file.suffix.lower() in ('.yml', '.yaml'):
            try:
                import yaml
                return yaml.safe_load(content)
            except ImportError:
                raise ImportError("PyYAML is required to load YAML config files")
        elif config_file.suffix.lower() == '.json':
            return json.loads(content)
        else:
            raise ValueError(f"Unsupported config file format: {config_file.suffix}")
    
    def _merge_configs(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Recursively merge configuration dictionaries"""
        result = base.copy()
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def _substitute_env_vars(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Substitute environment variables in configuration values"""
        env_var_pattern = re.compile(r'\$\{([^}]+)\}')
        
        def substitute_value(value):
            if isinstance(value, str):
                def replacer(match):
                    env_var = match.group(1)
                    default = None
                    
                    # Handle ${VAR:default} syntax
                    if ':' in env_var:
                        env_var, default = env_var.split(':', 1)
                    
                    return os.environ.get(env_var, default or match.group(0))
                
                return env_var_pattern.sub(replacer, value)
            elif isinstance(value, dict):
                return {k: substitute_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [substitute_value(item) for item in value]
            else:
                return value
        
        return substitute_value(config)
    
    def _validate_config(self, config: Dict[str, Any]):
        """Validate configuration values"""
        # Validate root directory
        root_dir = config.get('scan', {}).get('root_directory', '.')
        if not Path(root_dir).exists():
            print(f"Warning: Root directory {root_dir} does not exist")
        
        # Validate worker count
        max_workers = config.get('performance', {}).get('max_workers')
        if max_workers is not None and max_workers < 1:
            config['performance']['max_workers'] = 1
        
        # Validate threshold values
        fuzzy_threshold = config.get('hashing', {}).get('fuzzy_threshold', 0.85)
        if not 0 <= fuzzy_threshold <= 1:
            config['hashing']['fuzzy_threshold'] = 0.85
        
        # Validate file paths
        for report_type in ['json_file', 'csv_file', 'html_file']:
            report_path = config.get('output', {}).get('reports', {}).get(report_type)
            if report_path:
                report_dir = Path(report_path).parent
                if not report_dir.exists():
                    report_dir.mkdir(parents=True, exist_ok=True)
    
    def get_config(self) -> Dict[str, Any]:
        """Get the current configuration"""
        return self.config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """Set a configuration value using dot notation"""
        keys = key.split('.')
        config_ref = self.config
        
        for k in keys[:-1]:
            if k not in config_ref:
                config_ref[k] = {}
            config_ref = config_ref[k]
        
        config_ref[keys[-1]] = value
    
    def save(self, path: Optional[str] = None):
        """Save configuration to file"""
        save_path = Path(path or self.config_path or 'config.json')
        
        if save_path.suffix.lower() in ('.yml', '.yaml'):
            try:
                import yaml
                content = yaml.dump(self.config, default_flow_style=False, indent=2)
            except ImportError:
                raise ImportError("PyYAML is required to save YAML config files")
        else:
            content = json.dumps(self.config, indent=2)
        
        save_path.write_text(content, encoding='utf-8')
        self.logger.info(f"Configuration saved to {save_path}")
