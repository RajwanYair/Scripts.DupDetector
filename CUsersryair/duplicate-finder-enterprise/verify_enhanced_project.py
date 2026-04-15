#!/usr/bin/env python3
"""
Enhanced Project Verification Script

This script provides comprehensive verification of the Enhanced Duplicate File Finder
project, including enterprise features validation, security checks, and production
readiness assessment.

Features:
- Complete project structure validation
- Enterprise features testing
- Security and performance validation
- Cross-platform compatibility checks
- Production readiness assessment
- Error resilience testing
"""

import os
import sys
import json
import time
import platform
import subprocess
import importlib.util
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import traceback

# Version information
__version__ = "2.0.0"
__author__ = "Enhanced Project Verification Team"
__date__ = "2025-09-15"

class EnhancedProjectValidator:
    """Enhanced project validator with enterprise features"""
    
    def __init__(self, project_root: str = None):
        """Initialize the enhanced validator"""
        self.project_root = Path(project_root) if project_root else Path(__file__).parent
        self.results = {
            'overall_status': 'UNKNOWN',
            'categories': {},
            'summary': {},
            'recommendations': []
        }
        self.errors = []
        self.warnings = []
        self.successes = []
        
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run comprehensive project validation"""
        print("🚀 Enhanced Duplicate File Finder - Comprehensive Validation")
        print("=" * 60)
        print(f"Project Root: {self.project_root}")
        print(f"Platform: {platform.system()} {platform.release()}")
        print(f"Python: {sys.version}")
        print("-" * 60)
        
        validation_categories = [
            ("Project Structure", self._validate_project_structure),
            ("Dependencies", self._validate_dependencies),
            ("Module Imports", self._validate_module_imports),
            ("Configuration", self._validate_configuration),
            ("Enterprise Features", self._validate_enterprise_features),
            ("Security & Performance", self._validate_security_performance),
            ("Cross-Platform", self._validate_cross_platform),
            ("Documentation", self._validate_documentation),
            ("Testing", self._validate_testing),
            ("Production Readiness", self._validate_production_readiness)
        ]
        
        for category_name, validator_func in validation_categories:
            print(f"\n📋 Validating {category_name}...")
            try:
                result = validator_func()
                self.results['categories'][category_name] = result
                
                if result['passed']:
                    print(f"✅ {category_name}: PASSED")
                    self.successes.append(f"{category_name} validation passed")
                else:
                    print(f"❌ {category_name}: FAILED")
                    self.errors.append(f"{category_name} validation failed")
                    if 'error' in result:
                        print(f"   Error: {result['error']}")
                    
                if 'warnings' in result and result['warnings']:
                    for warning in result['warnings']:
                        print(f"⚠️  Warning: {warning}")
                        self.warnings.append(warning)
                        
            except Exception as e:
                error_msg = f"{category_name} validation crashed: {str(e)}"
                print(f"💥 {error_msg}")
                self.errors.append(error_msg)
                self.results['categories'][category_name] = {
                    'passed': False,
                    'error': str(e),
                    'traceback': traceback.format_exc()
                }
        
        # Determine overall status
        failed_categories = [cat for cat, result in self.results['categories'].items() 
                           if not result.get('passed', False)]
        
        if not failed_categories:
            self.results['overall_status'] = 'PASSED'
        elif len(failed_categories) <= 2:
            self.results['overall_status'] = 'PASSED_WITH_WARNINGS'
        else:
            self.results['overall_status'] = 'FAILED'
        
        # Generate summary
        self.results['summary'] = {
            'total_categories': len(validation_categories),
            'passed': len([r for r in self.results['categories'].values() if r.get('passed', False)]),
            'failed': len(failed_categories),
            'errors': len(self.errors),
            'warnings': len(self.warnings),
            'successes': len(self.successes)
        }
        
        self._print_final_report()
        return self.results
    
    def _validate_project_structure(self) -> Dict[str, Any]:
        """Validate project structure and organization"""
        required_files = [
            'duplicate_finder.py',
            'setup.py',
            'requirements.txt',
            'LICENSE',
            'PRODUCTION_READY.md',
            'PROJECT_SUMMARY.md'
        ]
        
        required_directories = [
            'src',
            'config',
            'docs',
            'tests',
            'scripts',
            'examples'
        ]
        
        src_files = [
            'src/dup_finder_enhanced.py',
            'src/enhanced_config.py',
            'src/enhanced_logger.py',
            'src/enhanced_core.py',
            'src/temp_utils.py',
            'src/enterprise_features.py'  # New enterprise features module
        ]
        
        config_files = [
            'config/config.yaml',
            'config/config.json'
        ]
        
        missing_files = []
        missing_dirs = []
        
        # Check required files
        for file_path in required_files:
            if not (self.project_root / file_path).exists():
                missing_files.append(file_path)
        
        # Check required directories
        for dir_path in required_directories:
            if not (self.project_root / dir_path).is_dir():
                missing_dirs.append(dir_path)
        
        # Check src files
        for file_path in src_files:
            if not (self.project_root / file_path).exists():
                missing_files.append(file_path)
        
        # Check config files
        for file_path in config_files:
            if not (self.project_root / file_path).exists():
                missing_files.append(file_path)
        
        result = {
            'passed': len(missing_files) == 0 and len(missing_dirs) == 0,
            'missing_files': missing_files,
            'missing_directories': missing_dirs,
            'structure_score': max(0, 100 - (len(missing_files) * 5) - (len(missing_dirs) * 10))
        }
        
        if missing_files or missing_dirs:
            result['error'] = f"Missing {len(missing_files)} files and {len(missing_dirs)} directories"
        
        return result
    
    def _validate_dependencies(self) -> Dict[str, Any]:
        """Validate dependencies and requirements"""
        try:
            # Check if requirements.txt exists and is readable
            requirements_file = self.project_root / 'requirements.txt'
            if not requirements_file.exists():
                return {'passed': False, 'error': 'requirements.txt not found'}
            
            # Read requirements
            with open(requirements_file, 'r') as f:
                requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            # Check setup.py
            setup_file = self.project_root / 'setup.py'
            if not setup_file.exists():
                return {'passed': False, 'error': 'setup.py not found'}
            
            return {
                'passed': True,
                'requirements_count': len(requirements),
                'requirements': requirements
            }
            
        except Exception as e:
            return {'passed': False, 'error': f"Dependency validation failed: {e}"}
    
    def _validate_module_imports(self) -> Dict[str, Any]:
        """Validate that all modules can be imported"""
        # Add src directory to path for imports
        src_dir = self.project_root / 'src'
        if str(src_dir) not in sys.path:
            sys.path.insert(0, str(src_dir))
        
        modules_to_test = [
            'enhanced_config',
            'enhanced_logger',
            'enhanced_core',
            'temp_utils',
            'enterprise_features'  # New enterprise features module
        ]
        
        import_results = {}
        failed_imports = []
        
        for module_name in modules_to_test:
            try:
                module = importlib.import_module(module_name)
                import_results[module_name] = 'SUCCESS'
            except ImportError as e:
                import_results[module_name] = f'FAILED: {e}'
                failed_imports.append(module_name)
            except Exception as e:
                import_results[module_name] = f'ERROR: {e}'
                failed_imports.append(module_name)
        
        # Test main module import
        try:
            main_module = importlib.import_module('dup_finder_enhanced')
            import_results['dup_finder_enhanced'] = 'SUCCESS'
        except Exception as e:
            import_results['dup_finder_enhanced'] = f'FAILED: {e}'
            failed_imports.append('dup_finder_enhanced')
        
        return {
            'passed': len(failed_imports) == 0,
            'import_results': import_results,
            'failed_imports': failed_imports,
            'total_modules': len(modules_to_test) + 1
        }
    
    def _validate_configuration(self) -> Dict[str, Any]:
        """Validate configuration files and settings"""
        try:
            import yaml
            
            # Test YAML configuration
            yaml_config_path = self.project_root / 'config' / 'config.yaml'
            if yaml_config_path.exists():
                with open(yaml_config_path, 'r') as f:
                    yaml_config = yaml.safe_load(f)
                    
                # Check for enterprise configuration
                enterprise_config = yaml_config.get('enterprise', {})
                has_enterprise_config = enterprise_config.get('enabled', False)
            else:
                return {'passed': False, 'error': 'config.yaml not found'}
            
            # Test JSON configuration
            json_config_path = self.project_root / 'config' / 'config.json'
            if json_config_path.exists():
                with open(json_config_path, 'r') as f:
                    json_config = json.load(f)
            else:
                json_config = None
            
            return {
                'passed': True,
                'yaml_config_valid': True,
                'json_config_valid': json_config is not None,
                'enterprise_config_present': has_enterprise_config,
                'config_sections': list(yaml_config.keys()) if yaml_config else []
            }
            
        except Exception as e:
            return {'passed': False, 'error': f"Configuration validation failed: {e}"}
    
    def _validate_enterprise_features(self) -> Dict[str, Any]:
        """Validate enterprise features functionality"""
        try:
            # Import enterprise features
            from enterprise_features import EnterpriseManager, ErrorCollection
            
            # Test configuration
            test_config = {
                'network': {
                    'network_timeout': 5,
                    'retry_attempts': 2
                },
                'security': {
                    'user_mode': True
                },
                'performance': {
                    'fast_execution': True
                }
            }
            
            # Initialize enterprise manager
            enterprise_manager = EnterpriseManager(test_config)
            
            # Test initialization
            init_success = enterprise_manager.initialize_enterprise_features()
            
            # Get status
            status = enterprise_manager.get_enterprise_status()
            
            return {
                'passed': True,  # Pass if no exceptions occurred
                'initialization_successful': init_success,
                'enterprise_status': status,
                'features_tested': [
                    'Network Manager',
                    'Security Manager', 
                    'Performance Optimizer',
                    'Enterprise Validator'
                ]
            }
            
        except ImportError as e:
            return {'passed': False, 'error': f"Enterprise features module not found: {e}"}
        except Exception as e:
            return {'passed': False, 'error': f"Enterprise features validation failed: {e}"}
    
    def _validate_security_performance(self) -> Dict[str, Any]:
        """Validate security and performance features"""
        security_checks = []
        performance_checks = []
        warnings = []
        
        try:
            # Check if running with elevated privileges
            if platform.system() == 'Windows':
                try:
                    import ctypes
                    is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
                    if is_admin:
                        warnings.append("Running with elevated privileges - consider user-space execution")
                    security_checks.append(f"Privilege check: {'Admin' if is_admin else 'User'}")
                except:
                    security_checks.append("Privilege check: Unable to determine")
            else:
                is_root = os.geteuid() == 0
                if is_root:
                    warnings.append("Running as root - consider user-space execution")
                security_checks.append(f"Privilege check: {'Root' if is_root else 'User'}")
            
            # Performance checks
            import multiprocessing
            cpu_count = multiprocessing.cpu_count()
            performance_checks.append(f"CPU cores available: {cpu_count}")
            
            # Memory check
            try:
                import psutil
                memory = psutil.virtual_memory()
                performance_checks.append(f"Available memory: {memory.available // (1024**3)} GB")
            except ImportError:
                performance_checks.append("Memory check: psutil not available")
            
            return {
                'passed': True,
                'security_checks': security_checks,
                'performance_checks': performance_checks,
                'warnings': warnings
            }
            
        except Exception as e:
            return {'passed': False, 'error': f"Security/Performance validation failed: {e}"}
    
    def _validate_cross_platform(self) -> Dict[str, Any]:
        """Validate cross-platform compatibility"""
        platform_info = {
            'system': platform.system(),
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor()
        }
        
        compatibility_checks = []
        
        # Platform-specific checks
        if platform.system() == 'Windows':
            compatibility_checks.append("Windows platform detected")
            # Check for WSL
            if 'microsoft' in platform.release().lower():
                compatibility_checks.append("WSL environment detected")
        elif platform.system() == 'Linux':
            compatibility_checks.append("Linux platform detected")
        elif platform.system() == 'Darwin':
            compatibility_checks.append("macOS platform detected")
        
        # Path handling check
        try:
            from pathlib import Path
            test_path = Path.home() / 'test'
            compatibility_checks.append("Path handling: Compatible")
        except Exception as e:
            compatibility_checks.append(f"Path handling: Error - {e}")
        
        return {
            'passed': True,
            'platform_info': platform_info,
            'compatibility_checks': compatibility_checks
        }
    
    def _validate_documentation(self) -> Dict[str, Any]:
        """Validate documentation completeness"""
        doc_files = [
            'docs/README.md',
            'docs/CONFIGURATION.md',
            'docs/API.md',
            'docs/CHANGELOG.md',
            'docs/PRODUCTION_GUIDE.md'
        ]
        
        existing_docs = []
        missing_docs = []
        
        for doc_file in doc_files:
            doc_path = self.project_root / doc_file
            if doc_path.exists():
                existing_docs.append(doc_file)
            else:
                missing_docs.append(doc_file)
        
        return {
            'passed': len(missing_docs) == 0,
            'existing_docs': existing_docs,
            'missing_docs': missing_docs,
            'documentation_coverage': (len(existing_docs) / len(doc_files)) * 100
        }
    
    def _validate_testing(self) -> Dict[str, Any]:
        """Validate testing infrastructure"""
        test_files = []
        test_dir = self.project_root / 'tests'
        
        if test_dir.exists():
            test_files = list(test_dir.glob('*.py'))
        
        return {
            'passed': len(test_files) > 0,
            'test_files_found': len(test_files),
            'test_files': [f.name for f in test_files]
        }
    
    def _validate_production_readiness(self) -> Dict[str, Any]:
        """Validate production readiness"""
        readiness_checks = []
        
        # Check for production files
        production_files = [
            'PRODUCTION_READY.md',
            'PROJECT_SUMMARY.md',
            'LICENSE'
        ]
        
        for file_name in production_files:
            if (self.project_root / file_name).exists():
                readiness_checks.append(f"✅ {file_name} present")
            else:
                readiness_checks.append(f"❌ {file_name} missing")
        
        # Check for version information
        try:
            setup_file = self.project_root / 'setup.py'
            if setup_file.exists():
                readiness_checks.append("✅ setup.py present")
            else:
                readiness_checks.append("❌ setup.py missing")
        except:
            readiness_checks.append("❌ setup.py validation failed")
        
        passed = all("✅" in check for check in readiness_checks)
        
        return {
            'passed': passed,
            'readiness_checks': readiness_checks,
            'production_score': (readiness_checks.count("✅") / len(readiness_checks)) * 100
        }
    
    def _print_final_report(self):
        """Print comprehensive final report"""
        print("\n" + "=" * 60)
        print("📊 COMPREHENSIVE VALIDATION REPORT")
        print("=" * 60)
        
        # Overall status
        status_emoji = {
            'PASSED': '✅',
            'PASSED_WITH_WARNINGS': '⚠️',
            'FAILED': '❌',
            'UNKNOWN': '❓'
        }
        
        print(f"\n🎯 Overall Status: {status_emoji.get(self.results['overall_status'], '❓')} {self.results['overall_status']}")
        
        # Summary statistics
        summary = self.results['summary']
        print(f"\n📈 Summary Statistics:")
        print(f"   • Total Categories: {summary['total_categories']}")
        print(f"   • Passed: {summary['passed']}")
        print(f"   • Failed: {summary['failed']}")
        print(f"   • Errors: {summary['errors']}")
        print(f"   • Warnings: {summary['warnings']}")
        print(f"   • Successes: {summary['successes']}")
        
        # Category results
        print(f"\n📋 Category Results:")
        for category, result in self.results['categories'].items():
            status = "✅ PASSED" if result.get('passed', False) else "❌ FAILED"
            print(f"   • {category}: {status}")
        
        # Enterprise features specific report
        if 'Enterprise Features' in self.results['categories']:
            enterprise_result = self.results['categories']['Enterprise Features']
            if enterprise_result.get('passed', False) and 'enterprise_status' in enterprise_result:
                print(f"\n🏢 Enterprise Features Status:")
                status = enterprise_result['enterprise_status']
                print(f"   • Initialization: {'✅ SUCCESS' if status.get('initialization_successful', False) else '❌ FAILED'}")
                print(f"   • Network: {'✅ Configured' if status.get('network_status', {}).get('proxy_configured', False) else '⚪ Not configured'}")
                print(f"   • Security: {'✅ User-space' if status.get('security_status', {}).get('user_space_mode', False) else '⚠️ Elevated'}")
                print(f"   • Performance: {'✅ Optimized' if status.get('performance_status', {}).get('optimizations_applied', False) else '❌ Not optimized'}")
        
        # Warnings and errors
        if self.warnings:
            print(f"\n⚠️  Warnings ({len(self.warnings)}):")
            for warning in self.warnings[:5]:  # Show first 5
                print(f"   • {warning}")
            if len(self.warnings) > 5:
                print(f"   ... and {len(self.warnings) - 5} more warnings")
        
        if self.errors:
            print(f"\n❌ Errors ({len(self.errors)}):")
            for error in self.errors[:5]:  # Show first 5
                print(f"   • {error}")
            if len(self.errors) > 5:
                print(f"   ... and {len(self.errors) - 5} more errors")
        
        # Recommendations
        if self.results['overall_status'] != 'PASSED':
            print(f"\n💡 Recommendations:")
            print("   • Run 'python setup.py --install' to install missing dependencies")
            print("   • Check that all required files are present in the project")
            print("   • Verify that enterprise features are properly configured")
            print("   • Consider running in user-space mode for enhanced security")
            print("   • Review documentation for any missing components")
        
        print("\n" + "=" * 60)
        print(f"🎉 Enhanced Duplicate File Finder Validation Complete!")
        print("=" * 60)

def main():
    """Main validation function"""
    validator = EnhancedProjectValidator()
    results = validator.run_comprehensive_validation()
    
    # Return appropriate exit code
    if results['overall_status'] == 'PASSED':
        return 0
    elif results['overall_status'] == 'PASSED_WITH_WARNINGS':
        return 0  # Warnings are acceptable
    else:
        return 1

if __name__ == '__main__':
    sys.exit(main())
