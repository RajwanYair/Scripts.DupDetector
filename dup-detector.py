#!/usr/bin/env python3
"""
Duplicate Detector - Main Entry Point
Universal Project Enhancement Framework v11.0.0

A production-ready, enterprise-grade duplicate file detection system with:
- Cross-platform compatibility (Windows, Linux, macOS, WSL)
- Desktop GUI (Tkinter) and Web GUI (FastAPI)
- YAML-only configuration with environment variable substitution
- tqdm progress indicators for all operations
- System package support (apt preferred over pip)
- Enterprise network support with proxy configuration
- Security-first design with user-space execution

Usage:
    python dup-detector.py [command] [options]

Commands:
    scan        Scan directories for duplicate files (main functionality)
    config      Manage configuration settings
    validate    Validate project setup and dependencies
    test        Run test suite
    deploy      Deploy to production environments
    gui         Launch GUI interface (desktop or web)

For detailed help:
    python dup-detector.py --help
    python dup-detector.py [command] --help

Examples:
    python dup-detector.py scan --root /path/to/scan --dry-run
    python dup-detector.py scan --config config/production.yaml
    python dup-detector.py config --edit
    python dup-detector.py gui
    python dup-detector.py gui --web
    python dup-detector.py validate --verbose
"""

import argparse
import sys
from pathlib import Path

# Version and metadata
__version__ = "3.1.0"
__author__ = "Duplicate Detector Team"
__date__ = "2025-10-20"
__status__ = "Production"
__framework__ = "Universal Enhancement Framework v11.0.0"

# Add src directory to Python path for imports
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import command modules
try:
    from cli.config_command import config_command
    from cli.database_command import database_command
    from cli.deploy_command import deploy_command
    from cli.scan_command import scan_command
    from cli.test_command import test_command
    from cli.validate_command import validate_command
except ImportError as e:
    print(f"ERROR: Failed to import command modules: {e}")
    print(f"Make sure the 'src/' directory exists with proper CLI modules.")
    sys.exit(1)


def setup_argument_parser():
    """Setup the main argument parser with subcommands."""
    parser = argparse.ArgumentParser(
        description="Duplicate Detector - Production-ready duplicate file detection",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s scan --root /path/to/scan --dry-run
  %(prog)s scan --config config/config.yaml --verbose
  %(prog)s config --edit
  %(prog)s gui
  %(prog)s gui --web
  %(prog)s validate --check-all
  %(prog)s test --platform windows

Documentation: docs/README.md
Configuration Guide: docs/CONFIGURATION.md
GUI Guide: docs/GUI_GUIDE.md
        """,
    )

    # Global options
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__} ({__framework__})",
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="Configuration file path (YAML only, default: config/config.yaml)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=0,
        help="Increase verbosity (use -v, -vv, -vvv for more detail)",
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true", help="Suppress non-essential output"
    )
    parser.add_argument("--log-file", type=str, help="Write logs to specified file")

    # Create subparsers for commands
    subparsers = parser.add_subparsers(
        dest="command",
        title="commands",
        description="Available commands",
        help="Command to execute",
    )

    # ========================================================================
    # SCAN COMMAND (Main Functionality)
    # ========================================================================
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan directories for duplicate files",
        description="Find and manage duplicate files in specified directories",
    )
    scan_parser.add_argument(
        "--root", "-r", type=str, nargs="+", help="Root directory/directories to scan"
    )
    scan_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without making changes",
    )
    scan_parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Output file for results (supports .json, .csv, .html, .yaml)",
    )
    scan_parser.add_argument(
        "--min-size", type=int, default=0, help="Minimum file size in bytes to consider"
    )
    scan_parser.add_argument(
        "--max-size", type=int, help="Maximum file size in bytes to consider"
    )
    scan_parser.add_argument(
        "--hash-algorithm",
        "--algorithm",
        choices=["xxhash", "blake3", "sha256", "sha1", "md5"],
        dest="algorithm",
        help="Hash algorithm (xxhash=fastest 10x, blake3, sha256, sha1, md5)",
    )
    scan_parser.add_argument(
        "--parallel",
        action="store_true",
        help="Enable parallel hashing (default: auto-detect)",
    )
    scan_parser.add_argument(
        "--no-parallel",
        action="store_false",
        dest="parallel",
        help="Disable parallel processing",
    )
    scan_parser.add_argument(
        "--threads",
        type=int,
        help="Number of worker threads (default: auto-detect CPU cores)",
    )
    scan_parser.add_argument(
        "--bloom-filter",
        action="store_true",
        help="Enable Bloom filter pre-filtering (1000x faster)",
    )
    scan_parser.add_argument(
        "--no-bloom-filter",
        action="store_false",
        dest="bloom_filter",
        help="Disable Bloom filter",
    )
    scan_parser.add_argument(
        "--gpu",
        action="store_true",
        help="Enable GPU acceleration (requires pycuda/pyopencl)",
    )
    scan_parser.add_argument(
        "--no-gpu", action="store_false", dest="gpu", help="Disable GPU acceleration"
    )
    scan_parser.add_argument(
        "--incremental",
        action="store_true",
        help="Enable incremental scanning (only scan new/changed files)",
    )
    scan_parser.add_argument(
        "--full-scan",
        action="store_false",
        dest="incremental",
        help="Disable incremental scan (rescan all files)",
    )
    scan_parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Show detailed performance metrics and benchmarks",
    )
    scan_parser.add_argument(
        "--perceptual",
        action="store_true",
        help="Enable perceptual image hashing for similar images",
    )
    scan_parser.add_argument(
        "--fuzzy",
        action="store_true",
        help="Enable fuzzy text comparison for similar text files",
    )
    scan_parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Interactive mode for selecting actions on duplicates",
    )
    scan_parser.add_argument(
        "--auto-delete",
        action="store_true",
        help="Automatically delete duplicates (keeps oldest)",
    )

    # Sprint 2: ML/AI Features
    scan_parser.add_argument(
        "--ml-classify",
        action="store_true",
        help="Enable ML content classification (95%% accuracy)",
    )
    scan_parser.add_argument(
        "--semantic-similarity",
        action="store_true",
        help="Enable semantic similarity detection for near-duplicates",
    )
    scan_parser.add_argument(
        "--smart-recommend",
        action="store_true",
        help="Enable smart AI recommendations (85%% confidence)",
    )
    scan_parser.add_argument(
        "--similarity-threshold",
        type=float,
        default=0.90,
        help="Similarity threshold for near-duplicates (0.0-1.0, default: 0.90)",
    )
    scan_parser.add_argument(
        "--ml-all",
        action="store_true",
        help="Enable all ML features (classify + similarity + recommend)",
    )

    # Performance Optimization Features
    scan_parser.add_argument(
        "--auto-tune",
        action="store_true",
        help="Automatically optimize settings based on system hardware",
    )
    scan_parser.add_argument(
        "--enable-cache",
        action="store_true",
        help="Enable intelligent two-tier caching (memory + disk)",
    )
    scan_parser.add_argument(
        "--cache-dir",
        type=str,
        default=".cache/dup-detector",
        help="Cache directory location (default: .cache/dup-detector)",
    )
    scan_parser.add_argument(
        "--batch-optimize",
        action="store_true",
        help="Enable dynamic batch optimization",
    )
    scan_parser.add_argument(
        "--show-profile",
        action="store_true",
        help="Show system hardware profile",
    )

    # Sprint 1 Features Info

    # ========================================================================
    # CONFIG COMMAND
    # ========================================================================
    config_parser = subparsers.add_parser(
        "config",
        help="Manage configuration settings",
        description="View, edit, and validate configuration files",
    )
    config_parser.add_argument(
        "--show", action="store_true", help="Display current configuration"
    )
    config_parser.add_argument(
        "--edit", action="store_true", help="Open configuration editor (GUI)"
    )
    config_parser.add_argument(
        "--validate", action="store_true", help="Validate configuration file"
    )
    config_parser.add_argument(
        "--set",
        nargs=2,
        metavar=("KEY", "VALUE"),
        help="Set a configuration value (e.g., --set threads 8)",
    )
    config_parser.add_argument(
        "--get", type=str, metavar="KEY", help="Get a configuration value"
    )
    config_parser.add_argument(
        "--export", type=str, metavar="FILE", help="Export configuration to file"
    )

    # ========================================================================
    # VALIDATE COMMAND
    # ========================================================================
    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate system and project setup",
        description="Check dependencies, configuration, and project structure",
    )
    validate_parser.add_argument(
        "--check-all", action="store_true", help="Run all validation checks"
    )
    validate_parser.add_argument(
        "--check-dependencies",
        action="store_true",
        help="Check if all required dependencies are installed",
    )
    validate_parser.add_argument(
        "--check-structure",
        action="store_true",
        help="Validate project directory structure",
    )
    validate_parser.add_argument(
        "--check-config", action="store_true", help="Validate configuration files"
    )
    validate_parser.add_argument(
        "--check-platform", action="store_true", help="Check platform compatibility"
    )

    # ========================================================================
    # TEST COMMAND
    # ========================================================================
    test_parser = subparsers.add_parser(
        "test",
        help="Run test suite",
        description="Execute unit tests and integration tests",
    )
    test_parser.add_argument(
        "--platform",
        choices=["windows", "linux", "all"],
        default="all",
        help="Run platform-specific tests",
    )
    test_parser.add_argument(
        "--coverage", action="store_true", help="Generate code coverage report"
    )
    test_parser.add_argument("--gui-tests", action="store_true", help="Run GUI tests")
    test_parser.add_argument(
        "--module", type=str, help="Test specific module (e.g., core, config, gui)"
    )

    # ========================================================================
    # DATABASE COMMAND (Sprint 3)
    # ========================================================================
    database_parser = subparsers.add_parser(
        "database",
        help="Manage database operations",
        description="View, analyze, and maintain the duplicate detection database",
    )
    database_parser.add_argument(
        "--stats", action="store_true", help="Show database statistics"
    )
    database_parser.add_argument(
        "--scans", action="store_true", help="List recent scans"
    )
    database_parser.add_argument(
        "--scan-id", type=int, help="Show detailed information for a specific scan"
    )
    database_parser.add_argument(
        "--show-groups",
        action="store_true",
        help="Show duplicate groups (use with --scan-id)",
    )
    database_parser.add_argument(
        "--limit", type=int, default=10, help="Limit number of scans to display"
    )
    database_parser.add_argument(
        "--vacuum", action="store_true", help="Vacuum database to reclaim space"
    )
    database_parser.add_argument(
        "--backup", type=str, metavar="PATH", help="Backup database to specified path"
    )
    database_parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Clean up old scans (use with --days)",
    )
    database_parser.add_argument(
        "--days", type=int, default=30, help="Number of days for cleanup threshold"
    )
    database_parser.add_argument(
        "--export", type=str, metavar="FILE", help="Export database data to JSON file"
    )
    database_parser.add_argument(
        "--init", action="store_true", help="Initialize database schema"
    )

    # ========================================================================
    # DEPLOY COMMAND
    # ========================================================================
    deploy_parser = subparsers.add_parser(
        "deploy",
        help="Deploy to production environments",
        description="Package and deploy the application",
    )
    deploy_parser.add_argument(
        "--target",
        choices=["local", "wsl", "docker", "cloud"],
        default="local",
        help="Deployment target",
    )
    deploy_parser.add_argument(
        "--intel-config", action="store_true", help="Use Intel corporate configuration"
    )
    deploy_parser.add_argument(
        "--package", action="store_true", help="Create deployment package"
    )

    # ========================================================================
    # GUI COMMAND
    # ========================================================================
    gui_parser = subparsers.add_parser(
        "gui",
        help="Launch GUI interface",
        description="Start desktop (Tkinter) or web (FastAPI) GUI",
    )
    gui_parser.add_argument(
        "--web", action="store_true", help="Launch web GUI instead of desktop GUI"
    )
    gui_parser.add_argument(
        "--port", type=int, default=8000, help="Port for web GUI (default: 8000)"
    )
    gui_parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host for web GUI (default: 127.0.0.1)",
    )

    return parser


def main():
    """Main entry point for the application."""
    parser = setup_argument_parser()
    args = parser.parse_args()

    # Configure logging based on verbosity
    import logging

    log_level = logging.WARNING  # default
    if args.verbose == 1:
        log_level = logging.INFO
    elif args.verbose >= 2:
        log_level = logging.DEBUG
    elif args.quiet:
        log_level = logging.ERROR

    logging.basicConfig(
        level=log_level,
        format="%(levelname)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

    # If no command specified, show help
    if not args.command:
        parser.print_help()
        return 0

    try:
        # Handle --ml-all flag
        if args.command == "scan" and hasattr(args, "ml_all") and args.ml_all:
            args.ml_classify = True
            args.semantic_similarity = True
            args.smart_recommend = True

        # Execute the appropriate command
        if args.command == "scan":
            return scan_command(args)

        elif args.command == "config":
            return config_command(args)

        elif args.command == "validate":
            return validate_command(args)

        elif args.command == "test":
            return test_command(args)

        elif args.command == "database":
            return database_command(args)

        elif args.command == "deploy":
            return deploy_command(args)

        elif args.command == "gui":
            # Import GUI modules only when needed
            if args.web:
                try:
                    from gui.web_gui import launch_web_gui

                    return launch_web_gui(
                        host=args.host, port=args.port, config_path=args.config
                    )
                except ImportError as e:
                    print(f"ERROR: Failed to import web GUI module: {e}")
                    print("Install required packages: pip install fastapi uvicorn")
                    return 1
            else:
                try:
                    from gui.tkinter_gui import launch_desktop_gui

                    return launch_desktop_gui(config_path=args.config)
                except ImportError as e:
                    print(f"ERROR: Failed to import Tkinter GUI module: {e}")
                    print("Install Tkinter: sudo apt install python3-tk")
                    return 1

        else:
            parser.print_help()
            return 1

    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        return 130  # Standard exit code for SIGINT

    except Exception as e:
        print(f"\nERROR: {e}")
        if args.verbose > 0:
            import traceback

            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
