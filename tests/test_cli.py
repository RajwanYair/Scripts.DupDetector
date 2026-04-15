"""
CLI Tests
Universal Project Enhancement Framework v11.0.0

Tests for CLI interface and command handlers.
"""

import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestCLICommands(unittest.TestCase):
    """Test CLI command structure."""
    
    def test_scan_command_exists(self):
        """Test that scan command module exists."""
        try:
            from cli import scan_command
            self.assertTrue(hasattr(scan_command, 'scan_command'))
        except ImportError:
            self.fail("scan_command module not found")
    
    def test_config_command_exists(self):
        """Test that config command module exists."""
        try:
            from cli import config_command
            self.assertTrue(hasattr(config_command, 'config_command'))
        except ImportError:
            self.fail("config_command module not found")
    
    def test_validate_command_exists(self):
        """Test that validate command module exists."""
        try:
            from cli import validate_command
            self.assertTrue(hasattr(validate_command, 'validate_command'))
        except ImportError:
            self.fail("validate_command module not found")


class TestProgressIndicators(unittest.TestCase):
    """Test tqdm progress indicators."""
    
    def test_tqdm_available(self):
        """Test that tqdm is available."""
        try:
            import tqdm
            self.assertTrue(True)
        except ImportError:
            self.fail("tqdm is not installed")


if __name__ == '__main__':
    unittest.main()
