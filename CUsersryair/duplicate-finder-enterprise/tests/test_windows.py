#!/usr/bin/env python3
"""
Windows-specific tests for Duplicate File Finder
Tests Windows-specific functionality and paths.
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path, WindowsPath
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

class TestWindowsSpecific(unittest.TestCase):
    """Test Windows-specific functionality."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="dup_test_win_"))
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
    
    def test_windows_paths(self):
        """Test handling of Windows-style paths."""
        if os.name != 'nt':
            self.skipTest("Windows-specific test")
        
        # Test Windows absolute path
        win_path = "C:\\Users\\test\\Documents"
        self.assertTrue(Path(win_path).is_absolute())
        
        # Test UNC path
        unc_path = "\\\\server\\share\\folder"
        self.assertTrue(Path(unc_path).is_absolute())
    
    def test_windows_drive_letters(self):
        """Test handling of Windows drive letters."""
        if os.name != 'nt':
            self.skipTest("Windows-specific test")
        
        # Create files with Windows-style paths
        test_file = self.temp_dir / "test.txt"
        test_file.write_text("test content")
        
        # Test that drive letter is handled correctly
        abs_path = test_file.resolve()
        self.assertTrue(abs_path.is_absolute())
        self.assertTrue(len(abs_path.parts[0]) == 3)  # "C:\\"
    
    def test_windows_long_paths(self):
        """Test handling of Windows long paths."""
        if os.name != 'nt':
            self.skipTest("Windows-specific test")
        
        # Create a nested directory structure
        long_path = self.temp_dir
        for i in range(10):
            long_path = long_path / f"very_long_directory_name_{i}"
        
        try:
            long_path.mkdir(parents=True, exist_ok=True)
            test_file = long_path / "test.txt"
            test_file.write_text("content")
            self.assertTrue(test_file.exists())
        except OSError as e:
            # This is expected on some systems without long path support
            self.skipTest(f"Long path support not available: {e}")
    
    def test_case_sensitivity(self):
        """Test case sensitivity handling on Windows."""
        if os.name != 'nt':
            self.skipTest("Windows-specific test")
        
        # Windows is case-insensitive for file names
        file1 = self.temp_dir / "TEST.txt"
        file2 = self.temp_dir / "test.txt"
        
        file1.write_text("content")
        
        # On Windows, these should refer to the same file
        self.assertEqual(file1.resolve(), file2.resolve())
    
    def test_windows_reserved_names(self):
        """Test handling of Windows reserved file names."""
        if os.name != 'nt':
            self.skipTest("Windows-specific test")
        
        reserved_names = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'LPT1']
        
        for name in reserved_names:
            with self.assertRaises(OSError):
                reserved_file = self.temp_dir / f"{name}.txt"
                reserved_file.write_text("test")


class TestConfigManagerWindows(unittest.TestCase):
    """Test ConfigManager with Windows-specific configurations."""
    
    def test_windows_config_paths(self):
        """Test configuration with Windows paths."""
        config_data = {
            'scan': {
                'root_directories': [
                    'C:\\Users\\test\\Documents',
                    'D:\\Data',
                    '\\\\server\\share'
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


class TestPerformanceWindows(unittest.TestCase):
    """Test performance on Windows."""
    
    def setUp(self):
        """Set up performance test environment."""
        self.temp_dir = Path(tempfile.mkdtemp(prefix="dup_perf_win_"))
        
        # Create multiple files for performance testing
        for i in range(100):
            file_path = self.temp_dir / f"file_{i:03d}.txt"
            file_path.write_text(f"Content for file {i}" * 100)
    
    def tearDown(self):
        """Clean up performance test environment."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_windows_file_scanning_performance(self):
        """Test file scanning performance on Windows."""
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


def run_windows_tests():
    """Run all Windows-specific tests."""
    print("Running Windows-specific tests...")
    print("=" * 50)
    
    # Check if running on Windows
    if os.name != 'nt':
        print("WARNING: Not running on Windows, some tests will be skipped.")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestWindowsSpecific))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigManagerWindows))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformanceWindows))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("Windows Test Summary:")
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
    success = run_windows_tests()
    sys.exit(0 if success else 1)
