#!/usr/bin/env python3
"""
Cross-Platform Installation Script
Universal Project Enhancement Framework v9.0.0 Compliant

This Python-first installation script replaces platform-specific scripts
and provides a unified installation experience across Windows, Linux, macOS, and WSL.

Features:
- Cross-platform compatibility
- Dependency checking and installation
- Virtual environment setup
- Configuration validation
- Enterprise deployment support
"""

import sys
import os
import platform
import subprocess
import shutil
import venv
from pathlib import Path
import tempfile
import json


class DuplicateFinderInstaller:
    """Cross-platform installer for Duplicate File Finder."""
    
    def __init__(self):
        self.platform = self._detect_platform()
        self.project_root = Path(__file__).parent.parent
        self.python_cmd = sys.executable
        
    def _detect_platform(self):
        """Detect the current platform and environment."""
        system = platform.system().lower()
        
        if system == "windows":
            return "windows"
        elif system == "linux":
            # Check if running in WSL
            try:
                with open("/proc/version", "r") as f:
                    if "microsoft" in f.read().lower():
                        return "wsl"
            except:
                pass
            return "linux"
        elif system == "darwin":
            return "macos"
        else:
            return "unknown"
    
    def install(self, mode="user", verbose=False, intel_config=False):
        """
        Install Duplicate File Finder.
        
        Args:
            mode: Installation mode ('user', 'system', 'portable', 'development')
            verbose: Enable verbose output
            intel_config: Use Intel corporate configuration
        """
        print("🔧 Duplicate File Finder Installation")
        print("=" * 50)
        print(f"Platform: {self.platform}")
        print(f"Mode: {mode}")
        print(f"Python: {platform.python_version()}")
        print()
        
        try:
            if not self._check_python_version():
                return False
            
            if mode == "development":
                return self._install_development(verbose, intel_config)
            elif mode == "portable":
                return self._install_portable(verbose, intel_config)
            elif mode == "system":
                return self._install_system(verbose, intel_config)
            else:  # user mode
                return self._install_user(verbose, intel_config)
                
        except Exception as e:
            print(f"❌ Installation failed: {e}")
            if verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def _check_python_version(self):
        """Check if Python version is supported."""
        if sys.version_info < (3, 8):
            print(f"❌ Python 3.8+ required (found {platform.python_version()})")
            print("Please upgrade Python and try again.")
            return False
        
        print(f"✅ Python {platform.python_version()} is supported")
        return True
    
    def _install_development(self, verbose, intel_config):
        """Install for development mode with virtual environment."""
        print("📦 Setting up development environment...")
        
        # Create virtual environment
        venv_path = self.project_root / "venv"
        if venv_path.exists():
            print("🔄 Removing existing virtual environment")
            shutil.rmtree(venv_path)
        
        print("🔧 Creating virtual environment")
        venv.create(venv_path, with_pip=True)
        
        # Get pip and python paths for the virtual environment
        if self.platform == "windows":
            pip_cmd = str(venv_path / "Scripts" / "pip.exe")
            python_cmd = str(venv_path / "Scripts" / "python.exe")
            activate_script = str(venv_path / "Scripts" / "activate.bat")
        else:
            pip_cmd = str(venv_path / "bin" / "pip")
            python_cmd = str(venv_path / "bin" / "python")
            activate_script = f"source {venv_path}/bin/activate"
        
        # Install dependencies
        requirements_file = self.project_root / "requirements.txt"
        if requirements_file.exists():
            print("📦 Installing dependencies")
            result = subprocess.run([
                pip_cmd, "install", "-r", str(requirements_file)
            ], capture_output=not verbose)
            
            if result.returncode != 0:
                print("❌ Failed to install dependencies")
                return False
        
        # Install optional dependencies for development
        dev_packages = [
            "pytest", "black", "flake8", "mypy", "coverage"
        ]
        
        print("🔧 Installing development tools")
        for package in dev_packages:
            subprocess.run([pip_cmd, "install", package], 
                         capture_output=not verbose)
        
        # Apply Intel configuration if requested
        if intel_config:
            self._apply_intel_config()
        
        # Test installation
        print("🧪 Testing installation")
        test_result = subprocess.run([
            python_cmd, str(self.project_root / "main_entry_point.py"), "validate"
        ], capture_output=True, text=True)
        
        if test_result.returncode == 0:
            print("✅ Development installation successful!")
            print(f"Virtual environment: {venv_path}")
            print(f"Activate with: {activate_script}")
            print()
            print("Quick start:")
            print(f"  {activate_script}")
            print(f"  python main_entry_point.py scan --help")
            return True
        else:
            print("❌ Installation validation failed")
            if verbose:
                print(test_result.stderr)
            return False
    
    def _install_user(self, verbose, intel_config):
        """Install for user mode (current user only)."""
        print("👤 Installing for current user...")
        
        # Install dependencies with --user flag
        requirements_file = self.project_root / "requirements.txt"
        if requirements_file.exists():
            print("📦 Installing dependencies")
            result = subprocess.run([
                self.python_cmd, "-m", "pip", "install", "--user",
                "-r", str(requirements_file)
            ], capture_output=not verbose)
            
            if result.returncode != 0:
                print("❌ Failed to install dependencies")
                return False
        
        # Apply Intel configuration if requested
        if intel_config:
            self._apply_intel_config()
        
        # Test installation
        return self._test_installation(verbose)
    
    def _install_system(self, verbose, intel_config):
        """Install system-wide (requires admin privileges)."""
        print("🔐 Installing system-wide (requires administrator privileges)")
        
        # Check if running with sufficient privileges
        if not self._has_admin_privileges():
            print("❌ Administrator privileges required for system installation")
            print("Run as administrator/sudo or choose user installation mode")
            return False
        
        # Install dependencies system-wide
        requirements_file = self.project_root / "requirements.txt"
        if requirements_file.exists():
            print("📦 Installing dependencies system-wide")
            result = subprocess.run([
                self.python_cmd, "-m", "pip", "install",
                "-r", str(requirements_file)
            ], capture_output=not verbose)
            
            if result.returncode != 0:
                print("❌ Failed to install dependencies")
                return False
        
        # Create system-wide script entry point
        self._create_system_entry_point()
        
        # Apply Intel configuration if requested
        if intel_config:
            self._apply_intel_config()
        
        return self._test_installation(verbose)
    
    def _install_portable(self, verbose, intel_config):
        """Create portable installation."""
        print("💼 Creating portable installation...")
        
        portable_dir = self.project_root / "portable"
        if portable_dir.exists():
            shutil.rmtree(portable_dir)
        
        portable_dir.mkdir()
        
        # Copy essential files
        essential_files = [
            "main_entry_point.py", "requirements.txt", "README.md", "LICENSE"
        ]
        
        for file_name in essential_files:
            src_file = self.project_root / file_name
            if src_file.exists():
                shutil.copy2(src_file, portable_dir / file_name)
        
        # Copy essential directories
        essential_dirs = ["src", "config", "docs"]
        for dir_name in essential_dirs:
            src_dir = self.project_root / dir_name
            if src_dir.exists():
                shutil.copytree(src_dir, portable_dir / dir_name)
        
        # Create portable launcher
        self._create_portable_launcher(portable_dir, intel_config)
        
        print(f"✅ Portable installation created: {portable_dir}")
        print("Copy this directory to any system and run the launcher script")
        
        return True
    
    def _has_admin_privileges(self):
        """Check if running with administrator privileges."""
        try:
            if self.platform == "windows":
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            else:
                return os.geteuid() == 0
        except:
            return False
    
    def _create_system_entry_point(self):
        """Create system-wide entry point script."""
        if self.platform == "windows":
            # Create batch file in system PATH
            script_content = f'''@echo off
"{self.python_cmd}" "{self.project_root / "main_entry_point.py"}" %*
'''
            script_path = Path(os.environ.get("WINDIR", "C:\\Windows")) / "dupfinder.bat"
        else:
            # Create shell script in /usr/local/bin
            script_content = f'''#!/bin/bash
"{self.python_cmd}" "{self.project_root / "main_entry_point.py"}" "$@"
'''
            script_path = Path("/usr/local/bin/dupfinder")
        
        try:
            with open(script_path, "w") as f:
                f.write(script_content)
            
            if self.platform != "windows":
                os.chmod(script_path, 0o755)
            
            print(f"✅ Created system entry point: {script_path}")
        except Exception as e:
            print(f"⚠️  Could not create system entry point: {e}")
    
    def _create_portable_launcher(self, portable_dir, intel_config):
        """Create launcher scripts for portable installation."""
        # Windows launcher
        win_launcher = portable_dir / "dupfinder.bat"
        win_content = f'''@echo off
cd /d "%~dp0"
python main_entry_point.py %*
'''
        with open(win_launcher, "w") as f:
            f.write(win_content)
        
        # Unix launcher
        unix_launcher = portable_dir / "dupfinder.sh"
        unix_content = f'''#!/bin/bash
cd "$(dirname "$0")"
python3 main_entry_point.py "$@"
'''
        with open(unix_launcher, "w") as f:
            f.write(unix_content)
        
        # Make Unix launcher executable
        try:
            os.chmod(unix_launcher, 0o755)
        except:
            pass
        
        print(f"✅ Created launchers: {win_launcher.name}, {unix_launcher.name}")
    
    def _apply_intel_config(self):
        """Apply Intel corporate configuration."""
        print("🏢 Applying Intel corporate configuration")
        
        intel_config = self.project_root / "config" / "config_intel.yaml"
        default_config = self.project_root / "config" / "config.yaml"
        
        if intel_config.exists():
            shutil.copy2(intel_config, default_config)
            print("✅ Intel configuration applied")
        else:
            print("⚠️  Intel configuration file not found")
    
    def _test_installation(self, verbose):
        """Test the installation."""
        print("🧪 Testing installation")
        
        test_result = subprocess.run([
            self.python_cmd, str(self.project_root / "main_entry_point.py"), "validate"
        ], capture_output=True, text=True)
        
        if test_result.returncode == 0:
            print("✅ Installation successful!")
            print()
            print("Usage:")
            print(f"  python {self.project_root / 'main_entry_point.py'} --help")
            print(f"  python {self.project_root / 'main_entry_point.py'} scan --help")
            return True
        else:
            print("❌ Installation validation failed")
            if verbose:
                print("Error output:")
                print(test_result.stderr)
            return False


def main():
    """Main installation entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Duplicate File Finder Installer")
    parser.add_argument(
        "--mode", 
        choices=["user", "system", "portable", "development"],
        default="user",
        help="Installation mode"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "--intel-config",
        action="store_true",
        help="Apply Intel corporate configuration"
    )
    
    args = parser.parse_args()
    
    installer = DuplicateFinderInstaller()
    success = installer.install(args.mode, args.verbose, args.intel_config)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())