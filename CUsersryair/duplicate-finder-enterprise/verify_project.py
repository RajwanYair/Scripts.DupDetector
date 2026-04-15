#!/usr/bin/env python3
"""
Project Verification Script
Verifies that the Duplicate File Finder project is correctly organized and functional.
"""

import os
import sys
from pathlib import Path
import importlib.util

def check_file_exists(file_path, description):
    """Check if a file exists and report the result."""
    if file_path.exists():
        print(f"✓ {description}: {file_path}")
        return True
    else:
        print(f"✗ {description}: {file_path} (MISSING)")
        return False

def check_directory_exists(dir_path, description):
    """Check if a directory exists and report the result."""
    if dir_path.exists() and dir_path.is_dir():
        print(f"✓ {description}: {dir_path}")
        return True
    else:
        print(f"✗ {description}: {dir_path} (MISSING)")
        return False

def check_python_module(module_path, module_name):
    """Check if a Python module can be imported."""
    try:
        spec = importlib.util.spec_from_file_location(module_name, module_path)
        if spec is None:
            print(f"✗ {module_name}: Cannot create module spec")
            return False
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print(f"✓ {module_name}: Module loads correctly")
        return True
    except Exception as e:
        print(f"✗ {module_name}: Import failed - {e}")
        return False

def main():
    """Main verification function."""
    print("Duplicate File Finder - Project Verification")
    print("=" * 50)
    
    project_root = Path(__file__).parent
    errors = 0
    
    print("\n1. Checking Project Structure...")
    print("-" * 30)
    
    # Check main directories
    directories = [
        (project_root / "src", "Source directory"),
        (project_root / "config", "Configuration directory"),
        (project_root / "tests", "Tests directory"),
        (project_root / "docs", "Documentation directory"),
        (project_root / "scripts", "Scripts directory"),
        (project_root / "examples", "Examples directory"),
    ]
    
    for dir_path, description in directories:
        if not check_directory_exists(dir_path, description):
            errors += 1
    
    print("\n2. Checking Core Files...")
    print("-" * 30)
    
    # Check main files
    main_files = [
        (project_root / "duplicate_finder.py", "Main entry point"),
        (project_root / "setup.py", "Setup script"),
        (project_root / "src" / "dup_finder_enhanced.py", "Main application"),
        (project_root / "src" / "enhanced_config.py", "Configuration manager"),
        (project_root / "src" / "enhanced_core.py", "Core components"),
        (project_root / "src" / "enhanced_logger.py", "Logger manager"),
        (project_root / "config" / "config.yaml", "YAML configuration"),
        (project_root / "config" / "config.json", "JSON configuration"),
    ]
    
    for file_path, description in main_files:
        if not check_file_exists(file_path, description):
            errors += 1
    
    print("\n3. Checking Documentation...")
    print("-" * 30)
    
    # Check documentation files
    doc_files = [
        (project_root / "docs" / "README.md", "Main README"),
        (project_root / "docs" / "CONFIGURATION.md", "Configuration guide"),
        (project_root / "docs" / "API.md", "API documentation"),
        (project_root / "docs" / "CHANGELOG.md", "Change log"),
    ]
    
    for file_path, description in doc_files:
        if not check_file_exists(file_path, description):
            errors += 1
    
    print("\n4. Checking Test Files...")
    print("-" * 30)
    
    # Check test files
    test_files = [
        (project_root / "tests" / "test_windows.py", "Windows test script"),
        (project_root / "tests" / "test_linux.py", "Linux test script"),
    ]
    
    for file_path, description in test_files:
        if not check_file_exists(file_path, description):
            errors += 1
    
    print("\n5. Checking Scripts...")
    print("-" * 30)
    
    # Check script files
    script_files = [
        (project_root / "scripts" / "install.bat", "Windows installer"),
        (project_root / "scripts" / "install.sh", "Linux installer"),
    ]
    
    for file_path, description in script_files:
        if not check_file_exists(file_path, description):
            errors += 1
    
    print("\n6. Checking Examples...")
    print("-" * 30)
    
    # Check example files
    example_files = [
        (project_root / "examples" / "basic_scan.py", "Basic scan example"),
        (project_root / "examples" / "advanced_config.py", "Advanced config example"),
    ]
    
    for file_path, description in example_files:
        if not check_file_exists(file_path, description):
            errors += 1
    
    print("\n7. Testing Python Module Imports...")
    print("-" * 30)
    
    # Add src to path for imports
    src_dir = project_root / "src"
    sys.path.insert(0, str(src_dir))
    
    # Check if modules can be imported
    modules = [
        (src_dir / "enhanced_config.py", "enhanced_config"),
        (src_dir / "enhanced_logger.py", "enhanced_logger"),
        (src_dir / "enhanced_core.py", "enhanced_core"),
    ]
    
    for module_path, module_name in modules:
        if module_path.exists():
            if not check_python_module(module_path, module_name):
                errors += 1
        else:
            print(f"✗ {module_name}: Module file missing")
            errors += 1
    
    print("\n8. Checking File Sizes...")
    print("-" * 30)
    
    # Check if files have reasonable sizes
    size_checks = [
        (project_root / "src" / "dup_finder_enhanced.py", "Main application", 30000),
        (project_root / "src" / "enhanced_core.py", "Core components", 25000),
        (project_root / "setup.py", "Setup script", 15000),
    ]
    
    for file_path, description, min_size in size_checks:
        if file_path.exists():
            size = file_path.stat().st_size
            if size >= min_size:
                print(f"✓ {description}: {size:,} bytes")
            else:
                print(f"⚠ {description}: {size:,} bytes (seems small)")
        else:
            print(f"✗ {description}: File missing")
            errors += 1
    
    print("\n" + "=" * 50)
    print("VERIFICATION SUMMARY")
    print("=" * 50)
    
    if errors == 0:
        print("✓ ALL CHECKS PASSED!")
        print("The project is correctly organized and ready for use.")
        print("\nTo get started:")
        print("1. Run: python setup.py --install")
        print("2. Run: python duplicate_finder.py --help")
        print("3. Try: python examples/basic_scan.py")
        return 0
    else:
        print(f"✗ {errors} ISSUES FOUND")
        print("Please fix the issues above before using the application.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
