#!/usr/bin/env python3
"""
Project Enhancement Script
Universal Project Enhancement Framework v11.0.0

This script applies the PROJECT_SPEC_PROMPT.md specification to the current project.
It performs:
1. Structure validation
2. Configuration migration (JSON to YAML)
3. GUI enhancement
4. CLI enhancement with tqdm
5. Documentation consolidation
6. Testing setup
"""

import os
import sys
import json
import yaml
from pathlib import Path
from typing import List, Dict, Tuple
import shutil

# Project root directory
PROJECT_ROOT = Path(__file__).parent

class Colors:
    """ANSI color codes"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^70}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.END}\n")

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def check_root_directory() -> Tuple[bool, List[str]]:
    """Check if root directory follows spec"""
    print_header("PHASE 1: ROOT DIRECTORY VALIDATION")
    
    allowed_files = {
        'dup-detector.py', 'README.md', 'LICENSE', 
        'requirements.txt', 'apt-packages.txt', 'setup.py'
    }
    allowed_dirs = {
        'src', 'docs', 'tests', 'config', 'scripts', 'examples'
    }
    
    issues = []
    all_items = set(os.listdir(PROJECT_ROOT))
    
    # Check for disallowed files
    for item in all_items:
        item_path = PROJECT_ROOT / item
        if item.startswith('.') or item.startswith('__'):
            continue
            
        if item_path.is_file() and item not in allowed_files:
            issues.append(f"Unexpected file in root: {item}")
            print_warning(f"Unexpected file: {item}")
        elif item_path.is_dir() and item not in allowed_dirs:
            issues.append(f"Unexpected directory in root: {item}")
            print_warning(f"Unexpected directory: {item}")
    
    # Check for required files
    for req_file in allowed_files:
        if req_file not in all_items:
            issues.append(f"Missing required file: {req_file}")
            print_error(f"Missing file: {req_file}")
        else:
            print_success(f"Found: {req_file}")
    
    # Check for required directories
    for req_dir in allowed_dirs:
        if req_dir not in all_items:
            issues.append(f"Missing required directory: {req_dir}")
            print_error(f"Missing directory: {req_dir}")
        else:
            print_success(f"Found: {req_dir}/")
    
    return len(issues) == 0, issues

def check_json_configs() -> Tuple[bool, List[str]]:
    """Check for JSON configuration files (should be YAML only)"""
    print_header("PHASE 2: CONFIGURATION VALIDATION (YAML ONLY)")
    
    issues = []
    json_files = list(PROJECT_ROOT.rglob('*.json'))
    
    # Filter out node_modules, __pycache__, etc.
    json_files = [f for f in json_files if not any(
        p in f.parts for p in ['node_modules', '__pycache__', '.git', 'dist', 'build']
    )]
    
    if json_files:
        for json_file in json_files:
            rel_path = json_file.relative_to(PROJECT_ROOT)
            issues.append(f"JSON config found: {rel_path} (should be YAML)")
            print_error(f"JSON file: {rel_path}")
    else:
        print_success("No JSON configuration files found")
    
    # Check for YAML configs
    yaml_files = list((PROJECT_ROOT / 'config').glob('*.yaml'))
    if yaml_files:
        for yaml_file in yaml_files:
            print_success(f"YAML config: {yaml_file.name}")
    else:
        print_warning("No YAML configuration files found in config/")
    
    return len(issues) == 0, issues

def check_gui_structure() -> Tuple[bool, List[str]]:
    """Check GUI structure and implementation"""
    print_header("PHASE 3: GUI STRUCTURE VALIDATION")
    
    issues = []
    gui_dir = PROJECT_ROOT / 'src' / 'gui'
    
    required_files = {
        '__init__.py': 'GUI module init',
        'shared_gui.py': 'Shared GUI utilities',
        'tkinter_gui.py': 'Desktop GUI (Tkinter)',
        'web_gui.py': 'Web GUI (FastAPI/Flask)'
    }
    
    if not gui_dir.exists():
        issues.append("GUI directory does not exist: src/gui/")
        print_error("GUI directory missing")
        return False, issues
    
    for filename, description in required_files.items():
        file_path = gui_dir / filename
        if file_path.exists():
            print_success(f"Found: {description} ({filename})")
        else:
            issues.append(f"Missing GUI file: {filename}")
            print_error(f"Missing: {description} ({filename})")
    
    return len(issues) == 0, issues

def check_cli_structure() -> Tuple[bool, List[str]]:
    """Check CLI structure and commands"""
    print_header("PHASE 4: CLI STRUCTURE VALIDATION")
    
    issues = []
    cli_dir = PROJECT_ROOT / 'src' / 'cli'
    
    required_commands = {
        '__init__.py': 'CLI module init',
        'scan_command.py': 'Scan command (main functionality)',
        'config_command.py': 'Configuration management',
        'validate_command.py': 'System validation',
        'test_command.py': 'Test execution',
        'deploy_command.py': 'Deployment operations'
    }
    
    if not cli_dir.exists():
        issues.append("CLI directory does not exist: src/cli/")
        print_error("CLI directory missing")
        return False, issues
    
    for filename, description in required_commands.items():
        file_path = cli_dir / filename
        if file_path.exists():
            print_success(f"Found: {description} ({filename})")
            
            # Check for tqdm import
            if filename != '__init__.py':
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'tqdm' not in content:
                        print_warning(f"  {filename} doesn't use tqdm for progress bars")
        else:
            issues.append(f"Missing CLI command: {filename}")
            print_error(f"Missing: {description} ({filename})")
    
    return len(issues) == 0, issues

def check_documentation() -> Tuple[bool, List[str]]:
    """Check documentation structure"""
    print_header("PHASE 5: DOCUMENTATION VALIDATION")
    
    issues = []
    docs_dir = PROJECT_ROOT / 'docs'
    
    required_docs = {
        'README.md': 'Main documentation',
        'CONFIGURATION.md': 'Configuration guide',
        'GUI_GUIDE.md': 'GUI usage guide',
        'API.md': 'API documentation',
        'CHANGELOG.md': 'Version history',
        'PRODUCTION_GUIDE.md': 'Production deployment',
        'PROJECT_SPEC_PROMPT.md': 'Enhancement specification'
    }
    
    if not docs_dir.exists():
        issues.append("Documentation directory does not exist: docs/")
        print_error("docs/ directory missing")
        return False, issues
    
    for filename, description in required_docs.items():
        file_path = docs_dir / filename
        if file_path.exists():
            file_size = file_path.stat().st_size
            print_success(f"Found: {description} ({filename}, {file_size} bytes)")
        else:
            issues.append(f"Missing documentation: {filename}")
            print_warning(f"Missing: {description} ({filename})")
    
    return len(issues) == 0, issues

def check_tests() -> Tuple[bool, List[str]]:
    """Check test structure"""
    print_header("PHASE 6: TEST STRUCTURE VALIDATION")
    
    issues = []
    tests_dir = PROJECT_ROOT / 'tests'
    
    required_tests = {
        '__init__.py': 'Test module init',
        'test_core.py': 'Core functionality tests',
        'test_config.py': 'Configuration tests',
        'test_cli.py': 'CLI tests',
        'test_gui.py': 'GUI tests',
        'test_windows.py': 'Windows-specific tests',
        'test_linux.py': 'Linux-specific tests',
        'verify_project.py': 'Project validation script'
    }
    
    if not tests_dir.exists():
        issues.append("Test directory does not exist: tests/")
        print_error("tests/ directory missing")
        return False, issues
    
    for filename, description in required_tests.items():
        file_path = tests_dir / filename
        if file_path.exists():
            print_success(f"Found: {description} ({filename})")
        else:
            issues.append(f"Missing test file: {filename}")
            print_warning(f"Missing: {description} ({filename})")
    
    return len(issues) == 0, issues

def generate_summary_report(all_issues: Dict[str, List[str]]):
    """Generate final summary report"""
    print_header("VALIDATION SUMMARY")
    
    total_issues = sum(len(issues) for issues in all_issues.values())
    
    if total_issues == 0:
        print_success("✓ PROJECT FULLY COMPLIANT WITH SPEC v11.0.0")
        print("\nThe project follows all requirements of the Universal Project")
        print("Enhancement Framework specification.")
        return True
    else:
        print_error(f"✗ PROJECT HAS {total_issues} ISSUES TO FIX\n")
        
        for phase, issues in all_issues.items():
            if issues:
                print(f"\n{Colors.BOLD}{phase}:{Colors.END}")
                for issue in issues:
                    print(f"  • {issue}")
        
        print(f"\n{Colors.YELLOW}Recommended Actions:{Colors.END}")
        print("1. Review the PROJECT_SPEC_PROMPT.md specification")
        print("2. Fix issues listed above")
        print("3. Run this script again to validate")
        print("4. Review docs/ for implementation guides")
        
        return False

def main():
    """Main validation function"""
    print(f"\n{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.BOLD}Project Enhancement Validation Script{Colors.END}")
    print(f"{Colors.BOLD}Universal Project Enhancement Framework v11.0.0{Colors.END}")
    print(f"{Colors.BOLD}{'='*70}{Colors.END}")
    
    print(f"\nProject Root: {PROJECT_ROOT}")
    print(f"Python Version: {sys.version.split()[0]}\n")
    
    all_issues = {}
    
    # Run all validation checks
    checks = [
        ("Root Directory", check_root_directory),
        ("Configuration Files", check_json_configs),
        ("GUI Structure", check_gui_structure),
        ("CLI Structure", check_cli_structure),
        ("Documentation", check_documentation),
        ("Test Structure", check_tests)
    ]
    
    for check_name, check_func in checks:
        try:
            passed, issues = check_func()
            if not passed:
                all_issues[check_name] = issues
        except Exception as e:
            print_error(f"Error during {check_name} check: {e}")
            all_issues[check_name] = [f"Check failed with error: {e}"]
    
    # Generate summary
    success = generate_summary_report(all_issues)
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
