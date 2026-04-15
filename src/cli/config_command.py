"""
Config Command Handler
Universal Project Enhancement Framework v9.0.0 Compliant

Handles the 'config' command for configuration management.
"""

import json
import logging
import os
from pathlib import Path

import yaml


def handle_config(args, logger):
    """Handle the config command."""
    # Determine action from boolean flags
    if hasattr(args, "show") and args.show:
        logger.info("Executing config command: show")
        return show_config(args, logger)
    elif hasattr(args, "validate") and args.validate:
        logger.info("Executing config command: validate")
        return validate_config_files(args, logger)
    elif hasattr(args, "edit") and args.edit:
        logger.info("Executing config command: edit")
        return edit_config(args, logger)
    elif hasattr(args, "set") and args.set:
        logger.info(f"Executing config command: set {args.set[0]}={args.set[1]}")
        return set_config_value(args, logger)
    elif hasattr(args, "get") and args.get:
        logger.info(f"Executing config command: get {args.get}")
        return get_config_value(args, logger)
    elif hasattr(args, "export") and args.export:
        logger.info(f"Executing config command: export to {args.export}")
        return export_config(args, logger)
    else:
        # Default: show config
        logger.info("No action specified, showing config")
        return show_config(args, logger)


def show_config(args, logger):
    """Show current configuration."""
    try:
        from enhanced_config import ConfigManager

        config_path = args.config or "config/config.yaml"
        config_manager = ConfigManager(config_path)
        config = config_manager.get_config()

        print("\n📋 Current Configuration")
        print("=" * 50)
        print(yaml.dump(config, default_flow_style=False, indent=2))

        return 0
    except Exception as e:
        logger.error(f"Error showing configuration: {e}")
        return 1


def validate_config_files(args, logger):
    """Validate all configuration files."""
    logger.info("Validating configuration files")

    config_dir = Path(__file__).parent.parent.parent / "config"
    results = []

    if not config_dir.exists():
        print("❌ Configuration directory not found")
        return 1

    print("\n🔍 Configuration Validation Report")
    print("=" * 50)

    # Check all YAML files in config directory
    for config_file in config_dir.glob("*.yaml"):
        result = validate_single_config(config_file, logger)
        results.append(result)

        status = "✅ VALID" if result["valid"] else "❌ INVALID"
        print(f"{config_file.name}: {status}")

        if result.get("errors"):
            for error in result["errors"]:
                print(f"  - {error}")

    all_valid = all(r["valid"] for r in results)
    print("\n" + "=" * 50)

    if all_valid:
        print("✅ All configuration files are valid!")
        return 0
    else:
        print("❌ Some configuration files have errors.")
        return 1


def validate_single_config(config_file, logger):
    """Validate a single configuration file."""
    try:
        with open(config_file, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)

        errors = []

        # Basic structure validation
        if not isinstance(config, dict):
            errors.append("Configuration must be a dictionary")
            return {"valid": False, "errors": errors}

        # Validate required sections (basic validation)
        required_sections = ["scan", "performance", "hashing"]
        for section in required_sections:
            if section not in config:
                errors.append(f"Missing required section: {section}")

        # Validate scan section
        if "scan" in config and isinstance(config["scan"], dict):
            scan_config = config["scan"]
            if "root_directory" not in scan_config:
                errors.append("scan.root_directory is required")

        return {"valid": len(errors) == 0, "errors": errors}

    except yaml.YAMLError as e:
        return {"valid": False, "errors": [f"YAML syntax error: {e}"]}
    except Exception as e:
        return {"valid": False, "errors": [f"Error reading file: {e}"]}


def reset_config(args, logger):
    """Reset configuration to defaults."""
    logger.info("Resetting configuration to defaults")

    config_dir = Path(__file__).parent.parent.parent / "config"
    backup_dir = config_dir / "backup"

    try:
        # Create backup directory
        backup_dir.mkdir(exist_ok=True)

        # Backup existing config
        main_config = config_dir / "config.yaml"
        if main_config.exists():
            import datetime
            import shutil

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = backup_dir / f"config_backup_{timestamp}.yaml"
            shutil.copy2(main_config, backup_file)
            logger.info(f"Backed up existing config to {backup_file}")

        # Reset to default (this would regenerate the default config)
        print("⚠️  Config reset functionality not fully implemented yet.")
        print("Please manually restore config.yaml from a known good state.")

        return 0

    except Exception as e:
        logger.error(f"Error resetting configuration: {e}")
        return 1


def edit_config(args, logger):
    """Open configuration in editor."""
    import subprocess

    try:
        config_path = Path(args.config or "config/config.yaml")
        if not config_path.exists():
            logger.error(f"Configuration file not found: {config_path}")
            return 1

        # Use system editor
        editor = os.environ.get("EDITOR", os.environ.get("VISUAL", "nano"))
        subprocess.run([editor, str(config_path)])
        print(f"✅ Configuration edited: {config_path}")
        return 0
    except Exception as e:
        logger.error(f"Error editing configuration: {e}")
        return 1


def set_config_value(args, logger):
    """Set a configuration value."""
    try:
        from enhanced_config import ConfigManager

        config_path = args.config or "config/config.yaml"
        config_manager = ConfigManager(config_path)
        config = config_manager.get_config()

        key, value = args.set
        keys = key.split(".")

        # Navigate nested dict
        target = config
        for k in keys[:-1]:
            target = target.setdefault(k, {})
        target[keys[-1]] = value

        # Save config
        with open(config_path, "w") as f:
            yaml.dump(config, f, default_flow_style=False, indent=2)

        print(f"✅ Set {key} = {value}")
        return 0
    except Exception as e:
        logger.error(f"Error setting configuration: {e}")
        return 1


def get_config_value(args, logger):
    """Get a configuration value."""
    try:
        from enhanced_config import ConfigManager

        config_path = args.config or "config/config.yaml"
        config_manager = ConfigManager(config_path)
        config = config_manager.get_config()

        keys = args.get.split(".")
        value = config
        for k in keys:
            value = value.get(k)
            if value is None:
                print(f"❌ Key not found: {args.get}")
                return 1

        print(f"{args.get}: {value}")
        return 0
    except Exception as e:
        logger.error(f"Error getting configuration: {e}")
        return 1


def export_config(args, logger):
    """Export configuration to file."""
    import shutil

    try:
        config_path = args.config or "config/config.yaml"
        export_path = args.export

        shutil.copy2(config_path, export_path)
        print(f"✅ Exported configuration to: {export_path}")
        return 0
    except Exception as e:
        logger.error(f"Error exporting configuration: {e}")
        return 1


# Legacy compatibility wrapper
def config_command(args):
    """Wrapper for handle_config to maintain compatibility."""
    import logging

    logger = logging.getLogger(__name__)
    return handle_config(args, logger)
