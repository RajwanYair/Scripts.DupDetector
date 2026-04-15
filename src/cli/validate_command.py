"""
Validate Command Handler
Universal Project Enhancement Framework v9.0.0 Compliant

Handles the 'validate' command for system and project validation.
"""

import importlib
import logging
import os
import platform
import sys
from pathlib import Path


def handle_validate(args, logger):
    """Handle the validate command."""
    logger.info("Executing validate command")

    validation_results = {
        "platform": validate_platform(logger),
        "dependencies": (
            validate_dependencies(logger) if args.check_dependencies else None
        ),
        "configuration": validate_configuration(logger),
        "project_structure": validate_project_structure(logger),
    }

    # Print results
    print("\n🔍 System Validation Report")
    print("=" * 50)

    all_passed = True

    for category, result in validation_results.items():
        if result is None:
            continue

        status = "✅ PASS" if result["status"] else "❌ FAIL"
        print(f"{category.replace('_', ' ').title()}: {status}")

        if result.get("details"):
            for detail in result["details"]:
                print(f"  - {detail}")

        if not result["status"]:
            all_passed = False

    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All validations passed!")
        return 0
    else:
        print("❌ Some validations failed. Please review the issues above.")
        return 1


def validate_platform(logger):
    """Validate platform compatibility."""
    logger.debug("Validating platform compatibility")

    details = []
    platform_info = platform.platform()
    python_version = platform.python_version()

    details.append(f"Platform: {platform_info}")
    details.append(f"Python: {python_version}")
    details.append(f"Architecture: {platform.machine()}")

    # Check Python version
    python_ok = sys.version_info >= (3, 8)
    if not python_ok:
        details.append("⚠️  Python 3.8+ required")

    # Check if running in WSL
    if "microsoft" in platform.uname().release.lower():
        details.append("Running in WSL environment")

    return {"status": python_ok, "details": details}


def validate_dependencies(logger):
    """Validate Python dependencies."""
    logger.debug("Validating dependencies")

    details = []
    required_modules = [
        "yaml",
        "hashlib",
        "pathlib",
        "argparse",
        "logging",
        "json",
        "concurrent.futures",
    ]

    optional_modules = ["PIL", "imagehash", "fuzzywuzzy", "blake3"]

    all_required_ok = True

    # Check required modules
    for module in required_modules:
        try:
            importlib.import_module(module)
            details.append(f"✅ {module}")
        except ImportError:
            details.append(f"❌ {module} (required)")
            all_required_ok = False

    # Check optional modules
    for module in optional_modules:
        try:
            importlib.import_module(module)
            details.append(f"✅ {module} (optional)")
        except ImportError:
            details.append(f"⚠️  {module} (optional, enhances functionality)")

    return {"status": all_required_ok, "details": details}


def validate_configuration(logger):
    """Validate configuration files."""
    logger.debug("Validating configuration")

    details = []
    config_dir = Path(__file__).parent.parent.parent / "config"

    required_configs = ["config.yaml"]
    optional_configs = ["config_intel.yaml", "production.yaml", "development.yaml"]

    config_ok = True

    if not config_dir.exists():
        details.append("❌ Config directory not found")
        return {"status": False, "details": details}

    # Check required configs
    for config_file in required_configs:
        config_path = config_dir / config_file
        if config_path.exists():
            details.append(f"✅ {config_file}")
        else:
            details.append(f"❌ {config_file} (required)")
            config_ok = False

    # Check optional configs
    for config_file in optional_configs:
        config_path = config_dir / config_file
        if config_path.exists():
            details.append(f"✅ {config_file} (optional)")
        else:
            details.append(f"⚠️  {config_file} (optional)")

    return {"status": config_ok, "details": details}


def validate_project_structure(logger):
    """Validate project directory structure."""
    logger.debug("Validating project structure")

    details = []
    project_root = Path(__file__).parent.parent.parent

    required_dirs = ["src", "config", "docs"]
    optional_dirs = ["tests", "scripts", "examples"]
    required_files = ["duplicate_finder.py", "requirements.txt", "README.md"]

    structure_ok = True

    # Check directories
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists() and dir_path.is_dir():
            details.append(f"✅ {dir_name}/ directory")
        else:
            details.append(f"❌ {dir_name}/ directory (required)")
            structure_ok = False

    for dir_name in optional_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists() and dir_path.is_dir():
            details.append(f"✅ {dir_name}/ directory (optional)")
        else:
            details.append(f"⚠️  {dir_name}/ directory (recommended)")

    # Check files
    for file_name in required_files:
        file_path = project_root / file_name
        if file_path.exists() and file_path.is_file():
            details.append(f"✅ {file_name}")
        else:
            details.append(f"❌ {file_name} (required)")
            structure_ok = False

    return {"status": structure_ok, "details": details}


# Legacy compatibility wrapper
def validate_command(args):
    """Wrapper for handle_validate to maintain compatibility."""
    import logging

    logger = logging.getLogger(__name__)
    return handle_validate(args, logger)
