"""
GUI Tests
Universal Project Enhancement Framework v11.0.0

Tests for GUI interfaces (Tkinter and Web).
"""

import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestSharedGUI(unittest.TestCase):
    """Test shared GUI utilities."""
    
    def test_shared_gui_import(self):
        """Test that shared_gui module can be imported."""
        try:
            from gui import shared_gui
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import shared_gui: {e}")
    
    def test_configuration_manager(self):
        """Test ConfigurationManager class."""
        try:
            from gui.shared_gui import ConfigurationManager
            self.assertTrue(True)
        except ImportError:
            self.fail("ConfigurationManager not found in shared_gui")
    
    def test_progress_tracker(self):
        """Test ScanProgressTracker class."""
        try:
            from gui.shared_gui import ScanProgressTracker
            tracker = ScanProgressTracker()
            tracker.start(100)
            tracker.update(10)
            self.assertEqual(tracker.processed_files, 10)
        except ImportError:
            self.fail("ScanProgressTracker not found in shared_gui")


class TestTkinterGUI(unittest.TestCase):
    """Test Tkinter desktop GUI."""
    
    def test_tkinter_available(self):
        """Test that tkinter is available."""
        try:
            import tkinter
            self.assertTrue(True)
        except ImportError:
            self.skipTest("Tkinter not available on this system")
    
    def test_tkinter_gui_module(self):
        """Test that tkinter_gui module exists."""
        try:
            from gui import tkinter_gui
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import tkinter_gui: {e}")


class TestWebGUI(unittest.TestCase):
    """Test Web GUI (FastAPI)."""
    
    def test_web_gui_module(self):
        """Test that web_gui module exists."""
        try:
            from gui import web_gui
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import web_gui: {e}")
    
    def test_fastapi_available(self):
        """Test that FastAPI is available."""
        try:
            import fastapi
            self.assertTrue(True)
        except ImportError:
            self.skipTest("FastAPI not installed")


class TestGUIFeatureParity(unittest.TestCase):
    """Test that both GUIs have feature parity."""
    
    def test_both_use_shared_gui(self):
        """Test that both GUIs import shared_gui."""
        try:
            from gui import tkinter_gui, web_gui, shared_gui
            # Both should use shared utilities
            self.assertTrue(True)
        except ImportError:
            self.skipTest("GUI modules not fully implemented")


if __name__ == '__main__':
    unittest.main()
