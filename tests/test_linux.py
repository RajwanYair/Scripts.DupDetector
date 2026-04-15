#!/usr/bin/env python3
"""
Linux/WSL-specific tests for Duplicate File Finder
Tests Linux-specific functionality and paths.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path, PosixPath
import json

# Add the src directory to the Python path
script_dir = Path(__file__).parent.parent
src_dir = script_dir / "src"
sys.path.insert(0, str(src_dir))

try:
    from dup_finder_enhanced import DuplicateFinder
    from enhanced_config import ConfigManager
    from enhanced_core import HashManager, CacheManager
    from enhanced_logger import LoggerManager
except ImportError as e:
    print(f"Warning: Could not import modules: {e}")
    print("Some tests may be skipped.")

class TestLinuxSpecific(unittest.TestCase):
    """Test Linux-specific functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="dup_test_linux_"))
        self.config = {
            'scan': {
                'root_directories': [str(self.temp_dir)],
                'recursive': True,
                'follow_symlinks': False,
                'min_file_size': 0
            },
            'processing': {
                'hash_algorithm': 'blake3',
                'chunk_size': 1024,
                'max_workers': 2
            },
            'output': {
                'show_progress': False,
                'verbosity': 'WARNING'
            }
        }
    
    def tearDown(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_linux_paths(self):
        """Test handling of Linux-style paths."""
        if os.name == 'nt':
            self.skipTest("Linux-specific test")
        
        # Test Linux absolute path
        linux_path = "/home/user/documents"
        self.assertTrue(Path(linux_path).is_absolute())
        
        # Test relative path
        rel_path = "documents/files"
        self.assertFalse(Path(rel_path).is_absolute())
    
    def test_case_sensitivity(self):
        """Test case sensitivity handling on Linux."""
        if os.name == 'nt':
            self.skipTest("Linux-specific test")
        
        # Linux is case-sensitive for file names
        file1 = self.temp_dir / "TEST.txt"
        file2 = self.temp_dir / "test.txt"
        
        file1.write_text("content1")
        file2.write_text("content2")
        
        # On Linux, these should be different files
        self.assertTrue(file1.exists())
        self.assertTrue(file2.exists())
        self.assertNotEqual(file1.read_text(), file2.read_text())
    
    def test_symlinks(self):
        """Test symbolic link handling on Linux."""
        if os.name == 'nt':
            self.skipTest("Linux-specific test")
        
        # Create original file
        original = self.temp_dir / "original.txt"
        original.write_text("original content")
        
        # Create symbolic link
        symlink = self.temp_dir / "symlink.txt"
        try:
            symlink.symlink_to(original)
            
            self.assertTrue(symlink.is_symlink())
            self.assertTrue(symlink.exists())
            self.assertEqual(symlink.read_text(), "original content")
        except OSError as e:
            self.skipTest(f"Cannot create symlinks: {e}")
    
    def test_permissions(self):
        """Test file permission handling on Linux."""
        if os.name == 'nt':
            self.skipTest("Linux-specific test")
        
        # Create file with specific permissions
        test_file = self.temp_dir / "perm_test.txt"
        test_file.write_text("permission test")
        
        # Test readable file
        test_file.chmod(0o644)
        self.assertTrue(os.access(test_file, os.R_OK))
        
        # Test unreadable file
        test_file.chmod(0o000)
        self.assertFalse(os.access(test_file, os.R_OK))
        
        # Restore permissions for cleanup
        test_file.chmod(0o644)
    
    def test_hidden_files(self):
        """Test hidden file handling on Linux."""
        if os.name == 'nt':
            self.skipTest("Linux-specific test")
        
        # Create hidden file (starts with dot)
        hidden_file = self.temp_dir / ".hidden.txt"
        hidden_file.write_text("hidden content")
        
        self.assertTrue(hidden_file.exists())
        self.assertTrue(hidden_file.name.startswith('.'))


class TestConfigManagerLinux(unittest.TestCase):
    """Test ConfigManager with Linux-specific configurations."""
    
    def test_linux_config_paths(self):
        """Test configuration with Linux paths."""
        config_data = {
            'scan': {
                'root_directories': [
                    '/home/user/documents',
                    '/var/data',
                    '/mnt/external'
                ]
            }
        }
        
        try:
            config_manager = ConfigManager()
            config_manager.config = config_data
            
            # Test that paths are handled correctly
            paths = config_manager.get('scan.root_directories', [])
            self.assertIsInstance(paths, list)
            self.assertEqual(len(paths), 3)
        except NameError:
            self.skipTest("ConfigManager not available")


class TestPerformanceLinux(unittest.TestCase):
    """Test performance on Linux."""
    
    def setUp(self):
        """Set up performance test environment."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="dup_perf_linux_"))
        
        # Create multiple files for performance testing
        for i in range(100):
            file_path = self.temp_dir / f"file_{i:03d}.txt"
            file_path.write_text(f"Content for file {i}" * 100)
    
    def tearDown(self):
        """Clean up performance test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_linux_file_scanning_performance(self):
        """Test file scanning performance on Linux."""
        import time
        
        config = {
            'scan': {
                'root_directories': [str(self.temp_dir)],
                'recursive': True
            },
            'processing': {
                'hash_algorithm': 'blake3',
                'max_workers': 2
            },
            'output': {
                'show_progress': False,
                'verbosity': 'ERROR'
            }
        }
        
        try:
            start_time = time.time()
            duplicate_finder = DuplicateFinder(config)
            duplicates = duplicate_finder.find_duplicates()
            end_time = time.time()
            
            scan_time = end_time - start_time
            self.assertLess(scan_time, 30.0)  # Should complete within 30 seconds
            self.assertIsInstance(duplicates, dict)
            
        except NameError:
            self.skipTest("DuplicateFinder not available")


class TestWSLCompatibility(unittest.TestCase):
    """Test WSL-specific compatibility."""
    
    def test_wsl_environment_detection(self):
        """Test WSL environment detection."""
        # Check if running in WSL
        is_wsl = False
        try:
            with open('/proc/version', 'r') as f:
                version_info = f.read().lower()
                is_wsl = 'microsoft' in version_info or 'wsl' in version_info
        except FileNotFoundError:
            pass  # Not on Linux/WSL
        
        if is_wsl:
            print("Running in WSL environment")
            # Test Windows drive access in WSL
            windows_drives = ['/mnt/c', '/mnt/d']
            for drive in windows_drives:
                if Path(drive).exists():
                    print(f"Windows drive {drive} accessible in WSL")
                    break
    
    def test_wsl_cross_platform_paths(self):
        """Test cross-platform path handling in WSL."""
        # This test checks if we can handle both Linux and Windows-style paths
        paths_to_test = [
            '/home/user/documents',
            '/mnt/c/Users/user/Documents',
            'documents/files',
            '../data'
        ]
        
        for path_str in paths_to_test:
            path_obj = Path(path_str)
            # Should not raise exceptions
            self.assertIsInstance(str(path_obj), str)
            self.assertIsInstance(path_obj.is_absolute(), bool)


def run_linux_tests():
    """Run all Linux-specific tests."""
    print("Running Linux-specific tests...")
    print("=" * 50)
    
    # Check if running on Linux/WSL
    if os.name == 'nt':
        print("WARNING: Running on Windows, some tests will be skipped.")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestLinuxSpecific))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigManagerLinux))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformanceLinux))
    suite.addTests(loader.loadTestsFromTestCase(TestWSLCompatibility))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("Linux Test Summary:")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    return success


if __name__ == "__main__":
    success = run_linux_tests()
    sys.exit(0 if success else 1)
