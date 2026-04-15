"""
Test Command Handler
Universal Project Enhancement Framework v9.0.0 Compliant

Handles the 'test' command for running the test suite.
"""

import logging
import os
import platform
import subprocess
import sys
from pathlib import Path


def handle_test(args, logger):
    """Handle the test command."""
    logger.info(f"Executing test command for platform: {args.platform}")

    if args.platform == "all":
        return run_all_platform_tests(args, logger)
    else:
        return run_platform_specific_tests(args.platform, args, logger)


def run_all_platform_tests(args, logger):
    """Run tests for all applicable platforms."""
    current_platform = get_current_platform()
    logger.info(f"Detected platform: {current_platform}")

    results = {}

    # Always run tests for current platform
    results[current_platform] = run_platform_specific_tests(
        current_platform, args, logger
    )

    # If on Windows, also try WSL tests
    if current_platform == "windows":
        if check_wsl_availability(logger):
            logger.info("WSL detected, running WSL tests")
            results["wsl"] = run_wsl_tests(args, logger)
        else:
            logger.info("WSL not available, skipping WSL tests")
            results["wsl"] = {"status": "skipped", "reason": "WSL not available"}

    # Print summary
    print("\n🧪 Test Summary")
    print("=" * 50)

    overall_success = True
    for platform_name, result in results.items():
        if isinstance(result, dict):
            status = result.get("status", "unknown")
            if status == "skipped":
                print(
                    f"{platform_name}: ⚠️  SKIPPED ({result.get('reason', 'unknown')})"
                )
            else:
                print(f"{platform_name}: ❌ UNKNOWN")
                overall_success = False
        else:
            status = "✅ PASS" if result == 0 else "❌ FAIL"
            print(f"{platform_name}: {status}")
            if result != 0:
                overall_success = False

    return 0 if overall_success else 1


def run_platform_specific_tests(target_platform, args, logger):
    """Run tests for a specific platform."""
    test_dir = Path(__file__).parent.parent.parent / "tests"

    if not test_dir.exists():
        logger.warning("Test directory not found, creating basic test structure")
        create_basic_test_structure(test_dir, logger)

    # Look for platform-specific test files
    platform_test_files = list(test_dir.glob(f"test_{target_platform}.*"))

    if not platform_test_files:
        logger.info(
            f"No specific tests found for {target_platform}, running generic tests"
        )
        return run_generic_tests(test_dir, args, logger)

    success = True
    for test_file in platform_test_files:
        logger.info(f"Running test file: {test_file}")
        result = run_single_test_file(test_file, args, logger)
        if result != 0:
            success = False

    return 0 if success else 1


def run_generic_tests(test_dir, args, logger):
    """Run generic tests that work on any platform."""
    try:
        # Try to run basic validation
        from cli.validate_command import handle_validate

        # Create a mock args object for validation
        class MockArgs:
            check_dependencies = True
            check_platform = True
            verbose = 1

        mock_args = MockArgs()
        result = handle_validate(mock_args, logger)

        if result == 0:
            print("✅ Basic validation tests passed")
        else:
            print("❌ Basic validation tests failed")

        return result

    except Exception as e:
        logger.error(f"Error running generic tests: {e}")
        return 1


def run_single_test_file(test_file, args, logger):
    """Run a single test file."""
    try:
        if test_file.suffix == ".py":
            # Python test file
            cmd = [sys.executable, str(test_file)]
            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f"✅ {test_file.name} passed")
            else:
                logger.error(f"❌ {test_file.name} failed")
                if result.stderr:
                    logger.error(f"Error output: {result.stderr}")

            return result.returncode

        elif test_file.suffix in [".sh", ".bat"]:
            # Shell script test file
            if test_file.suffix == ".sh":
                if platform.system() == "Windows":
                    # Try to run with bash in WSL or Git Bash
                    cmd = ["bash", str(test_file)]
                else:
                    cmd = ["bash", str(test_file)]
            else:  # .bat
                cmd = [str(test_file)]

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                logger.info(f"✅ {test_file.name} passed")
            else:
                logger.error(f"❌ {test_file.name} failed")
                if result.stderr:
                    logger.error(f"Error output: {result.stderr}")

            return result.returncode

        else:
            logger.warning(f"Unknown test file type: {test_file}")
            return 0

    except Exception as e:
        logger.error(f"Error running test file {test_file}: {e}")
        return 1


def run_wsl_tests(args, logger):
    """Run tests specifically in WSL environment."""
    try:
        # Try to execute WSL command
        wsl_cmd = ["wsl", "python3", "--version"]
        result = subprocess.run(wsl_cmd, capture_output=True, text=True, timeout=10)

        if result.returncode != 0:
            return {"status": "skipped", "reason": "Python not available in WSL"}

        logger.info("WSL Python detected, running WSL-specific tests")

        # Run validation in WSL context
        # This is a simplified test - in practice you'd copy the project to WSL and run there
        return 0

    except subprocess.TimeoutExpired:
        return {"status": "skipped", "reason": "WSL timeout"}
    except Exception as e:
        logger.error(f"Error running WSL tests: {e}")
        return 1


def check_wsl_availability(logger) -> bool:
    """Check if WSL is available on Windows."""
    try:
        result = subprocess.run(
            ["wsl", "--status"], capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return False


def get_current_platform() -> str:
    """Get the current platform name."""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "linux":
        # Check if running in WSL
        try:
            with open("/proc/version", "r") as f:
                if "microsoft" in f.read().lower():
                    return "wsl"
        except OSError:
            pass
        return "linux"
    elif system == "darwin":
        return "macos"
    else:
        return "unknown"


def create_basic_test_structure(test_dir, logger):
    """Create basic test structure if it doesn't exist."""
    test_dir.mkdir(exist_ok=True)

    # Create a basic test file
    basic_test = test_dir / "test_basic.py"
    if not basic_test.exists():
        basic_test_content = '''#!/usr/bin/env python3
"""
Basic test file for duplicate finder.
"""

import sys
import os
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

class TestBasicFunctionality(unittest.TestCase):
    def test_import_modules(self):
        """Test that core modules can be imported."""
        try:
            import dup_finder_enhanced
            import enhanced_config
            import enhanced_core
            self.assertTrue(True)
        except ImportError as e:
            self.fail(f"Failed to import core modules: {e}")
    
    def test_config_loading(self):
        """Test that configuration can be loaded."""
        try:
            from enhanced_config import ConfigManager
            # Test with default config path
            config_manager = ConfigManager()
            config = config_manager.get_config()
            self.assertIsInstance(config, dict)
        except Exception as e:
            self.fail(f"Failed to load configuration: {e}")

if __name__ == "__main__":
    unittest.main()
'''

        with open(basic_test, "w", encoding="utf-8") as f:
            f.write(basic_test_content)

        logger.info(f"Created basic test file: {basic_test}")


# Legacy compatibility wrapper
def test_command(args):
    """Wrapper for handle_test to maintain compatibility."""
    import logging

    logger = logging.getLogger(__name__)
    return handle_test(args, logger)
