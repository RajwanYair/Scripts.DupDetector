import logging

class ConfigManager:
    DEFAULT_CONFIG = {
        'application': {'name': 'Duplicate File Finder', 'version': '3.0.0'},
        'scan': {'root_directory': '.', 'exclude_patterns': ['*.tmp', '*.log'], 'hash_algorithm': 'sha256'},
        'output': {'directory': './reports', 'formats': ['json', 'html']},
        'performance': {'max_workers': 4},
        'enterprise': {'enabled': False},
        'logging': {'level': 'INFO'},
        'temp': {'cleanup_on_exit': True, 'prefix': 'dupfinder_'}
    }
    
    def __init__(self, config_path=None):
        self.config_path = config_path
        self.config = self.DEFAULT_CONFIG.copy()
        self.logger = logging.getLogger(__name__)
    
    def get_config(self):
        return self.config
    
    def get(self, key, default=None):
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def validate_config(self):
        return True
    
    def get_config_summary(self):
        return {
            'config_file': str(self.config_path) if self.config_path else 'Default',
            'application_name': self.get('application.name', 'Unknown'),
            'scan_root': self.get('scan.root_directory', 'Not set')
        }
