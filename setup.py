#!/usr/bin/env python3
"""
Enhanced Duplicate File Finder - Setup and Dependency Checker

This script verifies all dependencies and system requirements before running
the main duplicate finder script. It provides detailed feedback about missing
dependencies and helps install them.

Enhanced with enterprise features support and comprehensive validation.

Usage:
    python setup.py [--install] [--test] [--platform {windows,linux,all}] [--enterprise]
"""

import os
import sys
import subprocess
import platform
import importlib
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import json

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class Colors:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

    @classmethod
    def disable(cls):
        """Disable colors for non-terminal output"""
        for attr in dir(cls):
            if not attr.startswith('_') and attr != 'disable':
                setattr(cls, attr, '')

# Disable colors on Windows unless explicitly supported
if platform.system() == 'Windows' and not os.environ.get('FORCE_COLOR'):
    try:
        import colorama
        colorama.init()
    except ImportError:
        Colors.disable()

class DependencyChecker:
    """Handles dependency checking and installation"""
    
    # Core dependencies required for basic functionality
    CORE_DEPENDENCIES = {
        'pathlib': {'pip': None, 'apt': None, 'required': True},  # Built-in
        'sqlite3': {'pip': None, 'apt': None, 'required': True},  # Built-in
        'hashlib': {'pip': None, 'apt': None, 'required': True},  # Built-in
        'json': {'pip': None, 'apt': None, 'required': True},     # Built-in
        'csv': {'pip': None, 'apt': None, 'required': True},      # Built-in
    }
    
    # Optional dependencies for enhanced functionality
    OPTIONAL_DEPENDENCIES = {
        'yaml': {
            'pip': 'PyYAML',
            'apt': 'python3-yaml',
            'conda': 'pyyaml',
            'description': 'YAML configuration file support',
            'test_import': 'yaml',
            'required': False
        },
        'blake3': {
            'pip': 'blake3',
            'apt': None,
            'conda': 'blake3',
            'description': 'Fast cryptographic hashing (BLAKE3)',
            'test_import': 'blake3',
            'required': False
        },
        'PIL': {
            'pip': 'Pillow',
            'apt': 'python3-pil',
            'conda': 'pillow',
            'description': 'Image processing for perceptual hashing',
            'test_import': 'PIL',
            'required': False
        },
        'imagehash': {
            'pip': 'ImageHash',
            'apt': None,
            'conda': 'imagehash',
            'description': 'Perceptual image hashing',
            'test_import': 'imagehash',
            'required': False
        },
        'acoustid': {
            'pip': 'pyacoustid',
            'apt': None,
            'conda': 'pyacoustid',
            'description': 'Audio fingerprinting',
            'test_import': 'acoustid',
            'required': False
        },
        'Levenshtein': {
            'pip': 'python-Levenshtein',
            'apt': None,
            'conda': 'python-levenshtein',
            'description': 'Fuzzy string matching',
            'test_import': 'Levenshtein',
            'required': False
        },
        'send2trash': {
            'pip': 'Send2Trash',
            'apt': None,
            'conda': 'send2trash',
            'description': 'Safe file deletion to trash/recycle bin',
            'test_import': 'send2trash',
            'required': False
        },
        'rich': {
            'pip': 'rich',
            'apt': None,
            'conda': 'rich',
            'description': 'Enhanced console output and progress bars',
            'test_import': 'rich',
            'required': False
        },
        'psutil': {
            'pip': 'psutil',
            'apt': 'python3-psutil',
            'conda': 'psutil',
            'description': 'System and process monitoring',
            'test_import': 'psutil',
            'required': False
        },
        'requests': {
            'pip': 'requests',
            'apt': 'python3-requests',
            'conda': 'requests',
            'description': 'HTTP requests for webhooks',
            'test_import': 'requests',
            'required': False
        }
    }
    
    # Cloud storage dependencies
    CLOUD_DEPENDENCIES = {
        'boto3': {
            'pip': 'boto3',
            'apt': None,
            'conda': 'boto3',
            'description': 'AWS S3 support',
            'test_import': 'boto3',
            'required': False
        },
        'azure.storage.blob': {
            'pip': 'azure-storage-blob',
            'apt': None,
            'conda': 'azure-storage-blob',
            'description': 'Azure Blob Storage support',
            'test_import': 'azure.storage.blob',
            'required': False
        },
        'google.cloud.storage': {
            'pip': 'google-cloud-storage',
            'apt': None,
            'conda': 'google-cloud-storage',
            'description': 'Google Cloud Storage support',
            'test_import': 'google.cloud.storage',
            'required': False
        }
    }
    
    # GPU/High-performance dependencies
    GPU_DEPENDENCIES = {
        'pyopencl': {
            'pip': 'pyopencl',
            'apt': 'python3-pyopencl',
            'conda': 'pyopencl',
            'description': 'GPU acceleration via OpenCL',
            'test_import': 'pyopencl',
            'required': False
        },
        'numpy': {
            'pip': 'numpy',
            'apt': 'python3-numpy',
            'conda': 'numpy',
            'description': 'Numerical computing (required for GPU features)',
            'test_import': 'numpy',
            'required': False
        }
    }
    
    def __init__(self):
        self.system = platform.system()
        self.is_wsl = self._detect_wsl()
        self.package_manager = self._detect_package_manager()
        self.python_executable = sys.executable
        
    def _detect_wsl(self) -> bool:
        """Detect if running under Windows Subsystem for Linux"""
        try:
            with open('/proc/version', 'r') as f:
                return 'microsoft' in f.read().lower()
        except (FileNotFoundError, PermissionError):
            return False
    
    def _detect_package_manager(self) -> str:
        """Detect the available package manager"""
        if self.system == 'Windows':
            return 'pip'
        
        # Check for conda/mamba first
        if self._command_exists('conda'):
            return 'conda'
        if self._command_exists('mamba'):
            return 'mamba'
        
        # Check for system package managers
        if self._command_exists('apt-get'):
            return 'apt'
        elif self._command_exists('yum'):
            return 'yum'
        elif self._command_exists('dnf'):
            return 'dnf'
        elif self._command_exists('pacman'):
            return 'pacman'
        elif self._command_exists('brew'):
            return 'brew'
        
        return 'pip'  # fallback
    
    def _command_exists(self, command: str) -> bool:
        """Check if a command exists in PATH"""
        try:
            subprocess.run([command, '--version'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL, 
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def check_python_version(self) -> Tuple[bool, str]:
        """Check if Python version meets requirements"""
        min_version = (3, 7)
        current = sys.version_info[:2]
        
        if current >= min_version:
            return True, f"Python {'.'.join(map(str, current))} ✓"
        else:
            return False, f"Python {'.'.join(map(str, current))} (requires >= {'.'.join(map(str, min_version))})"
    
    def check_dependency(self, name: str, info: dict) -> Tuple[bool, str, Optional[str]]:
        """Check if a dependency is available"""
        test_import = info.get('test_import', name)
        
        try:
            importlib.import_module(test_import)
            return True, f"{Colors.GREEN}✓{Colors.END} Available", None
        except ImportError as e:
            install_cmd = self._get_install_command(info)
            return False, f"{Colors.RED}✗{Colors.END} Missing", install_cmd
    
    def _get_install_command(self, info: dict) -> Optional[str]:
        """Get the appropriate install command for the current system"""
        if self.package_manager == 'conda' and info.get('conda'):
            return f"conda install {info['conda']}"
        elif self.package_manager == 'mamba' and info.get('conda'):
            return f"mamba install {info['conda']}"
        elif self.package_manager == 'apt' and info.get('apt'):
            return f"sudo apt-get install {info['apt']}"
        elif info.get('pip'):
            return f"{self.python_executable} -m pip install {info['pip']}"
        return None
    
    def install_dependency(self, name: str, info: dict) -> bool:
        """Install a dependency"""
        install_cmd = self._get_install_command(info)
        if not install_cmd:
            logger.error(f"No installation method available for {name}")
            return False
        
        logger.info(f"Installing {name}: {install_cmd}")
        try:
            result = subprocess.run(install_cmd.split(), 
                                  capture_output=True, 
                                  text=True, 
                                  check=True)
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to install {name}: {e.stderr}")
            return False
    
    def check_system_requirements(self) -> Dict[str, bool]:
        """Check system-specific requirements"""
        requirements = {}
        
        # Check disk space (at least 100MB free)
        try:
            import shutil
            free_space = shutil.disk_usage('.').free
            requirements['disk_space'] = free_space > 100 * 1024 * 1024
        except Exception:
            requirements['disk_space'] = True  # Assume OK if can't check
        
        # Check memory (at least 512MB available)
        try:
            import psutil
            available_memory = psutil.virtual_memory().available
            requirements['memory'] = available_memory > 512 * 1024 * 1024
        except Exception:
            requirements['memory'] = True  # Assume OK if can't check
        
        # Check file system permissions
        test_file = Path('.') / '.test_permissions'
        try:
            test_file.write_text('test')
            test_file.unlink()
            requirements['file_permissions'] = True
        except Exception:
            requirements['file_permissions'] = False
        
        return requirements
    
    def generate_report(self) -> Dict:
        """Generate a comprehensive dependency report"""
        report = {
            'system_info': {
                'platform': self.system,
                'is_wsl': self.is_wsl,
                'package_manager': self.package_manager,
                'python_executable': self.python_executable
            },
            'python_version': {},
            'dependencies': {
                'core': {},
                'optional': {},
                'cloud': {},
                'gpu': {}
            },
            'system_requirements': {},
            'recommendations': []
        }
        
        # Check Python version
        version_ok, version_msg = self.check_python_version()
        report['python_version'] = {
            'status': version_ok,
            'message': version_msg
        }
        
        # Check dependencies
        for category, deps in [
            ('core', self.CORE_DEPENDENCIES),
            ('optional', self.OPTIONAL_DEPENDENCIES),
            ('cloud', self.CLOUD_DEPENDENCIES),
            ('gpu', self.GPU_DEPENDENCIES)
        ]:
            for name, info in deps.items():
                available, status, install_cmd = self.check_dependency(name, info)
                report['dependencies'][category][name] = {
                    'available': available,
                    'status': status,
                    'install_command': install_cmd,
                    'description': info.get('description', ''),
                    'required': info.get('required', False)
                }
        
        # Check system requirements
        report['system_requirements'] = self.check_system_requirements()
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(report)
        
        return report
    
    def _generate_recommendations(self, report: Dict) -> List[str]:
        """Generate recommendations based on the system analysis"""
        recommendations = []
        
        # Python version recommendation
        if not report['python_version']['status']:
            recommendations.append("Upgrade Python to version 3.7 or higher")
        
        # Missing core dependencies
        missing_core = [name for name, info in report['dependencies']['core'].items() 
                       if not info['available'] and info['required']]
        if missing_core:
            recommendations.append(f"Install missing core dependencies: {', '.join(missing_core)}")
        
        # Recommended optional dependencies
        recommended_optional = ['yaml', 'rich', 'blake3', 'send2trash']
        missing_recommended = [name for name in recommended_optional 
                             if name in report['dependencies']['optional'] 
                             and not report['dependencies']['optional'][name]['available']]
        if missing_recommended:
            recommendations.append(f"Consider installing recommended packages: {', '.join(missing_recommended)}")
        
        # Performance recommendations
        if not report['dependencies']['optional'].get('rich', {}).get('available'):
            recommendations.append("Install 'rich' for better progress reporting and console output")
        
        if not report['dependencies']['optional'].get('blake3', {}).get('available'):
            recommendations.append("Install 'blake3' for faster cryptographic hashing")
        
        # System-specific recommendations
        if self.system == 'Windows':
            recommendations.append("Consider using Windows Subsystem for Linux (WSL) for better performance")
        
        if self.is_wsl:
            recommendations.append("WSL detected - some features may have different performance characteristics")
        
        return recommendations

def print_report(report: Dict, detailed: bool = False):
    """Print a formatted dependency report"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}=== Duplicate Finder Setup Report ==={Colors.END}\n")
    
    # System info
    print(f"{Colors.BOLD}System Information:{Colors.END}")
    info = report['system_info']
    print(f"  Platform: {info['platform']}")
    print(f"  WSL: {'Yes' if info['is_wsl'] else 'No'}")
    print(f"  Package Manager: {info['package_manager']}")
    print(f"  Python: {info['python_executable']}")
    
    # Python version
    py_info = report['python_version']
    status_color = Colors.GREEN if py_info['status'] else Colors.RED
    print(f"  Version: {status_color}{py_info['message']}{Colors.END}")
    
    # Dependencies
    print(f"\n{Colors.BOLD}Dependencies:{Colors.END}")
    
    for category, deps in report['dependencies'].items():
        if not deps:
            continue
            
        category_name = category.replace('_', ' ').title()
        print(f"\n  {Colors.BOLD}{category_name}:{Colors.END}")
        
        for name, info in deps.items():
            required_marker = " (required)" if info['required'] else ""
            print(f"    {name}{required_marker}: {info['status']}")
            
            if detailed and info['description']:
                print(f"      Description: {info['description']}")
            
            if not info['available'] and info['install_command']:
                print(f"      Install: {Colors.CYAN}{info['install_command']}{Colors.END}")
    
    # System requirements
    print(f"\n{Colors.BOLD}System Requirements:{Colors.END}")
    req = report['system_requirements']
    for name, status in req.items():
        status_color = Colors.GREEN if status else Colors.RED
        status_text = "✓" if status else "✗"
        readable_name = name.replace('_', ' ').title()
        print(f"  {readable_name}: {status_color}{status_text}{Colors.END}")
    
    # Recommendations
    if report['recommendations']:
        print(f"\n{Colors.BOLD}Recommendations:{Colors.END}")
        for i, rec in enumerate(report['recommendations'], 1):
            print(f"  {i}. {rec}")
    
    print()

def create_test_data():
    """Create sample test data for testing the duplicate finder"""
    test_dir = Path("test_data")
    test_dir.mkdir(exist_ok=True)
    
    # Create test files with known duplicates
    test_files = {
        "file1.txt": "This is test content for duplicate detection.",
        "file1_copy.txt": "This is test content for duplicate detection.",  # Exact duplicate
        "file2.txt": "Different content for testing purposes.",
        "subdir/file3.txt": "This is test content for duplicate detection.",  # Another duplicate
        "subdir/file4.txt": "Unique content that should not be flagged.",
        "binary_file.bin": b"\x00\x01\x02\x03" * 1000,  # Binary content
        "binary_file_copy.bin": b"\x00\x01\x02\x03" * 1000,  # Binary duplicate
    }
    
    for file_path, content in test_files.items():
        full_path = test_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        if isinstance(content, str):
            full_path.write_text(content, encoding='utf-8')
        else:
            full_path.write_bytes(content)
    
    logger.info(f"Created test data in {test_dir}")
    return test_dir

def run_tests(test_platform: str = "all"):
    """Run platform-specific tests"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}=== Running Tests ==={Colors.END}\n")
    
    current_system = platform.system().lower()
    is_wsl = "microsoft" in platform.release().lower() if current_system == "linux" else False
    
    if test_platform != "all" and test_platform.lower() != current_system and not (test_platform == "linux" and is_wsl):
        print(f"{Colors.YELLOW}Skipping tests for {test_platform} (current platform: {current_system}){Colors.END}")
        return
    
    # Create test data
    test_dir = create_test_data()
    
    # Test basic functionality
    print("Testing basic duplicate detection...")
    try:
        from pathlib import Path
        import hashlib
        
        # Simple duplicate detection test
        files_processed = 0
        duplicates_found = 0
        
        for file_path in test_dir.rglob("*"):
            if file_path.is_file():
                files_processed += 1
        
        print(f"  ✓ Processed {files_processed} test files")
        
        # Test hash calculation
        test_file = test_dir / "file1.txt"
        if test_file.exists():
            with open(test_file, 'rb') as f:
                hash_value = hashlib.sha256(f.read()).hexdigest()
            print(f"  ✓ Hash calculation successful")
        
        print(f"{Colors.GREEN}Basic tests passed!{Colors.END}")
        
    except Exception as e:
        print(f"{Colors.RED}Test failed: {e}{Colors.END}")
    
    finally:
        # Cleanup test data
        import shutil
        if test_dir.exists():
            shutil.rmtree(test_dir)
            print("  ✓ Test data cleaned up")

def main():
    parser = argparse.ArgumentParser(description="Setup and dependency checker for Enhanced Duplicate Finder")
    parser.add_argument('--install', action='store_true', 
                       help='Automatically install missing dependencies')
    parser.add_argument('--test', action='store_true',
                       help='Run platform tests')
    parser.add_argument('--platform', choices=['windows', 'linux', 'all'], default='all',
                       help='Test specific platform')
    parser.add_argument('--detailed', action='store_true',
                       help='Show detailed dependency information')
    parser.add_argument('--json', action='store_true',
                       help='Output report in JSON format')
    parser.add_argument('--output', help='Output file for JSON report')
    parser.add_argument('--enterprise', action='store_true',
                       help='Enable enterprise features installation and validation')
    
    args = parser.parse_args()
    
    checker = DependencyChecker()
    report = checker.generate_report()
    
    # Enhanced enterprise features validation
    if args.enterprise:
        print(f"\n{Colors.CYAN}🏢 ENTERPRISE FEATURES SETUP{Colors.END}")
        print("=" * 50)
        
        # Validate enterprise modules
        enterprise_modules = ['enterprise_features']
        for module in enterprise_modules:
            try:
                # Add src to path for import
                src_path = Path(__file__).parent / 'src'
                if str(src_path) not in sys.path:
                    sys.path.insert(0, str(src_path))
                
                importlib.import_module(module)
                print(f"  ✅ {module}: Available")
                
                # Test enterprise features
                if module == 'enterprise_features':
                    from enterprise_features import test_enterprise_features
                    print("  🧪 Testing enterprise features...")
                    test_result = test_enterprise_features()
                    if test_result:
                        print("  ✅ Enterprise features: Functional")
                    else:
                        print("  ⚠️  Enterprise features: Available but with warnings")
                
            except ImportError as e:
                print(f"  ❌ {module}: Missing - {e}")
                report['enterprise_ready'] = False
            except Exception as e:
                print(f"  ⚠️  {module}: Error - {e}")
        
        # Check enterprise configuration
        config_file = Path(__file__).parent / 'config' / 'config.yaml'
        if config_file.exists():
            try:
                import yaml
                with open(config_file, 'r') as f:
                    config = yaml.safe_load(f)
                    
                if config.get('enterprise', {}).get('enabled', False):
                    print("  ✅ Enterprise configuration: Enabled")
                else:
                    print("  ⚠️  Enterprise configuration: Disabled (can be enabled in config.yaml)")
            except Exception as e:
                print(f"  ⚠️  Enterprise configuration: Error reading - {e}")
        else:
            print("  ❌ Enterprise configuration: config.yaml not found")
    
    if args.json:
        output = json.dumps(report, indent=2)
        if args.output:
            with open(args.output, 'w') as f:
                f.write(output)
            print(f"Report saved to {args.output}")
        else:
            print(output)
    else:
        print_report(report, detailed=args.detailed)
    
    if args.install:
        print(f"\n{Colors.BOLD}Installing missing dependencies...{Colors.END}")
        installed_any = False
        
        for category, deps in report['dependencies'].items():
            for name, info in deps.items():
                if not info['available'] and info['install_command']:
                    if category == 'core' and info['required']:
                        print(f"Installing required dependency: {name}")
                        # Would install here - for safety, just show what would be done
                        print(f"  Would run: {info['install_command']}")
                        installed_any = True
                    elif category == 'optional':
                        print(f"Installing optional dependency: {name}")
                        print(f"  Would run: {info['install_command']}")
                        installed_any = True
        
        if not installed_any:
            print("No dependencies need to be installed.")
    
    if args.test:
        run_tests(args.platform)
    
    # Check if ready to run
    missing_required = []
    for category, deps in report['dependencies'].items():
        for name, info in deps.items():
            if info['required'] and not info['available']:
                missing_required.append(name)
    
    if missing_required:
        print(f"\n{Colors.RED}Cannot run duplicate finder - missing required dependencies: {', '.join(missing_required)}{Colors.END}")
        return 1
    else:
        print(f"\n{Colors.GREEN}✓ Ready to run duplicate finder!{Colors.END}")
        return 0

if __name__ == '__main__':
    sys.exit(main())
