"""
Configuration Tests
Universal Project Enhancement Framework v11.0.0

Tests for configuration management and YAML handling.
"""

import unittest
import sys
import yaml
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

try:
    from gui.shared_gui import ConfigurationManager
except ImportError:
    ConfigurationManager = None


class TestConfigurationManager(unittest.TestCase):
    """Test configuration management."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.config_file = self.temp_dir / "test_config.yaml"
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.config_file.exists():
            self.config_file.unlink()
        if self.temp_dir.exists():
            self.temp_dir.rmdir()
    
    @unittest.skipIf(ConfigurationManager is None, "ConfigurationManager not available")
    def test_default_config(self):
        """Test default configuration generation."""
        config_manager = ConfigurationManager(self.config_file)
        config = config_manager._get_default_config()
        
        self.assertIn('scanning', config)
        self.assertIn('performance', config)
        self.assertIn('logging', config)
    
    @unittest.skipIf(ConfigurationManager is None, "ConfigurationManager not available")
    def test_save_and_load(self):
        """Test saving and loading configuration."""
        config_manager = ConfigurationManager(self.config_file)
        test_config = {'test_key': 'test_value'}
        
        # Save configuration
        result = config_manager.save_config(test_config)
        self.assertTrue(result)
        self.assertTrue(self.config_file.exists())
        
        # Load configuration
        config_manager.load_config()
        self.assertEqual(config_manager.config.get('test_key'), 'test_value')
    
    def test_yaml_validation(self):
        """Test YAML file validation."""
        # Valid YAML
        valid_yaml = """
        key1: value1
        key2:
          nested: value2
        """
        
        try:
            parsed = yaml.safe_load(valid_yaml)
            self.assertIsNotNone(parsed)
        except yaml.YAMLError:
            self.fail("Valid YAML failed to parse")


class TestYAMLOnlyPolicy(unittest.TestCase):
    """Test that only YAML configs are used."""
    
    def test_no_json_configs(self):
        """Ensure no JSON configuration files exist."""
        project_root = Path(__file__).parent.parent
        config_dir = project_root / "config"
        
        if config_dir.exists():
            json_files = list(config_dir.glob("*.json"))
            self.assertEqual(len(json_files), 0, 
                           f"Found JSON config files: {json_files}")


if __name__ == '__main__':
    unittest.main()
