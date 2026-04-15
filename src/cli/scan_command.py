"""
Scan Command Handler - Sprint 1 & Sprint 2 Integration
Universal Project Enhancement Framework v11.0.0

Handles the 'scan' command using IntegratedDuplicateFinder or MLDuplicateFinder.
Supports all Sprint 1 and Sprint 2 features:
- High-performance hashing (xxHash, BLAKE3)
- Parallel processing
- Bloom filter pre-filtering
- GPU acceleration (optional)
- Incremental scanning
- Performance benchmarking
- ML content classification
- Semantic similarity detection
- Smart AI recommendations
- Auto-tuning and optimization
- Intelligent caching
- Dynamic batch processing
"""

import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml


def handle_scan(args, logger):
    """Handle the scan command with optimization and ML features."""

    # Auto-tune if requested
    if hasattr(args, "auto_tune") and args.auto_tune:
        logger.info("⚡ Auto-tuning configuration...")
        auto_tune_config(args, logger)

    # Show system profile if requested
    if hasattr(args, "show_profile") and args.show_profile:
        show_system_profile(logger)
        return 0

    # Check if ML features are requested
    use_ml = (
        (hasattr(args, "ml_classify") and args.ml_classify)
        or (hasattr(args, "semantic_similarity") and args.semantic_similarity)
        or (hasattr(args, "smart_recommend") and args.smart_recommend)
    )

    if use_ml:
        logger.info("🤖 Executing ML-powered scan")
        return handle_ml_scan(args, logger)
    else:
        logger.info("🚀 Executing standard high-performance scan")
        return handle_standard_scan(args, logger)


def handle_ml_scan(args, logger):
    """Handle scan with ML features."""
    try:
        from ml_duplicate_finder import MLDuplicateFinder

        # Load configuration
        config = load_config(args, logger)

        # Override config with CLI arguments
        apply_cli_overrides(config, args, logger)
        apply_ml_overrides(config, args, logger)

        # Create ML finder
        logger.info("Initializing MLDuplicateFinder...")
        finder = MLDuplicateFinder(config, logger)

        # Show capabilities
        show_ml_capabilities(finder, logger)

        # Get scan paths
        scan_paths = get_scan_paths(args, config, logger)
        if not scan_paths:
            logger.error(
                "No scan paths specified. Use --root or set scan.root_directory in config."
            )
            return 1

        # Run ML scan
        logger.info(f"Scanning {len(scan_paths)} path(s) with ML intelligence...")
        result = finder.find_duplicates(
            scan_paths, config.get("scan", {}).get("exclude_patterns", [])
        )

        # Display ML results
        display_ml_results(result, args, logger)

        # Save output if requested
        if hasattr(args, "output") and args.output:
            save_ml_output(result, args.output, logger)

        logger.info("✅ ML scan complete")
        return 0

    except ImportError as e:
        logger.error(f"Could not import ML modules: {e}")
        logger.error("Make sure Sprint 2 ML modules are available")
        return 1
    except Exception as e:
        logger.error(f"Error during ML scan: {e}", exc_info=True)
        return 1


def handle_standard_scan(args, logger):
    """Handle standard high-performance scan."""
    try:
        # Import integrated finder
        from integrated_finder import (
            ADVANCED_DEDUP_AVAILABLE,
            GPU_AVAILABLE,
            HIGH_PERF_AVAILABLE,
            IntegratedDuplicateFinder,
        )

        # Load configuration
        config = load_config(args, logger)

        # Override config with CLI arguments
        apply_cli_overrides(config, args, logger)

        # Create finder
        logger.info("Initializing IntegratedDuplicateFinder...")
        finder = IntegratedDuplicateFinder(config)

        # Show enabled features
        show_enabled_features(finder, logger)

        # Determine scan paths
        scan_paths = get_scan_paths(args, config, logger)
        if not scan_paths:
            logger.error(
                "No scan paths specified. Use --root or set scan.root_directory in config."
            )
            return 1

        # Get exclusion patterns
        exclude_patterns = config.get("scan", {}).get("exclude_patterns", [])

        # Run scan
        logger.info(f"Scanning {len(scan_paths)} path(s)...")
        result = finder.find_duplicates(scan_paths, exclude_patterns)

        # Display results
        display_results(result, args, logger)

        # Save output if requested
        if args.output:
            save_output(result, args.output, logger)

        # Performance report
        if hasattr(args, "benchmark") and args.benchmark:
            display_performance_report(finder, logger)

        logger.info("✅ Scan complete")
        return 0

    except ImportError as e:
        logger.error(f"Could not import IntegratedDuplicateFinder: {e}")
        logger.error("Make sure src/integrated_finder.py exists")
        return 1
    except Exception as e:
        logger.error(f"Error during scan: {e}", exc_info=True)
        return 1


def load_config(args, logger) -> Dict[str, Any]:
    """Load configuration from file."""
    config_path = (
        Path(args.config)
        if hasattr(args, "config") and args.config
        else Path("config/config.yaml")
    )

    if not config_path.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_default_config()

    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        logger.debug(f"Loaded config from: {config_path}")
        return config
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return get_default_config()


def get_default_config() -> Dict[str, Any]:
    """Get default configuration."""
    return {
        "hashing": {
            "algorithm": "xxhash",
            "parallel_hashing": True,
            "num_threads": 0,
            "use_high_performance": True,
        },
        "advanced_dedup": {
            "use_bloom_filter": True,
            "bloom_filter_size": 10000000,
            "incremental_scan": True,
        },
        "gpu": {"enabled": False, "backend": "auto", "fallback_to_cpu": True},
        "scan": {
            "root_directory": ".",
            "exclude_patterns": ["*.tmp", "*.log", "__pycache__/*"],
        },
    }


def apply_cli_overrides(config: Dict[str, Any], args, logger):
    """Override config with CLI arguments."""
    # Hash algorithm
    if hasattr(args, "algorithm") and args.algorithm:
        config["hashing"]["algorithm"] = args.algorithm
        logger.debug(f"Override algorithm: {args.algorithm}")

    # Parallel processing
    if hasattr(args, "parallel"):
        if args.parallel is not None:
            config["hashing"]["parallel_hashing"] = args.parallel
            logger.debug(f"Override parallel: {args.parallel}")

    # Threads
    if hasattr(args, "threads") and args.threads:
        config["hashing"]["num_threads"] = args.threads
        logger.debug(f"Override threads: {args.threads}")

    # Bloom filter
    if hasattr(args, "bloom_filter"):
        if args.bloom_filter is not None:
            config["advanced_dedup"]["use_bloom_filter"] = args.bloom_filter
            logger.debug(f"Override bloom_filter: {args.bloom_filter}")

    # GPU
    if hasattr(args, "gpu"):
        if args.gpu is not None:
            config["gpu"]["enabled"] = args.gpu
            logger.debug(f"Override GPU: {args.gpu}")

    # Incremental scan
    if hasattr(args, "incremental"):
        if args.incremental is not None:
            config["advanced_dedup"]["incremental_scan"] = args.incremental
            logger.debug(f"Override incremental: {args.incremental}")


def apply_ml_overrides(config: Dict[str, Any], args, logger):
    """Override config with ML CLI arguments."""
    if not "ml" in config:
        config["ml"] = {}

    # ML classification
    if hasattr(args, "ml_classify") and args.ml_classify:
        config["ml"]["classify"] = True
        logger.debug("ML classification enabled")

    # Semantic similarity
    if hasattr(args, "semantic_similarity") and args.semantic_similarity:
        config["ml"]["semantic_similarity"] = True
        logger.debug("Semantic similarity enabled")

    # Smart recommendations
    if hasattr(args, "smart_recommend") and args.smart_recommend:
        config["ml"]["smart_recommend"] = True
        logger.debug("Smart recommendations enabled")

    # Similarity threshold
    if hasattr(args, "similarity_threshold") and args.similarity_threshold:
        config["ml"]["similarity_threshold"] = args.similarity_threshold
        logger.debug(f"Similarity threshold: {args.similarity_threshold}")


def show_ml_capabilities(finder, logger):
    """Display ML capabilities."""
    capabilities = finder.get_capabilities()

    logger.info("\n🤖 ML Capabilities:")
    for feature, available in capabilities.items():
        status = "✅" if available else "❌"
        logger.info(f"  {status} {feature}")


def display_ml_results(result, args, logger):
    """Display ML scan results."""
    logger.info("\n" + "=" * 60)
    logger.info("ML SCAN RESULTS")
    logger.info("=" * 60)
    logger.info(f"Files scanned: {result.total_files_scanned}")
    logger.info(f"Scan time: {result.scan_duration:.2f}s")
    logger.info(f"Exact duplicates: {len(result.exact_duplicates)} groups")
    logger.info(f"Similar duplicates: {len(result.similar_duplicates)} groups")
    logger.info(f"Total duplicates found: {result.total_duplicates_found}")
    logger.info(
        f"Potential space saved: {result.potential_space_saved / (1024*1024):.2f} MB"
    )

    # Content type statistics
    if result.content_type_stats:
        logger.info("\n📊 Content Types:")
        for content_type, count in sorted(
            result.content_type_stats.items(), key=lambda x: x[1], reverse=True
        ):
            logger.info(f"  {content_type}: {count} files")

    # Recommendation summary
    if result.recommendations_summary:
        logger.info("\n💡 Recommendations:")
        for action, count in sorted(result.recommendations_summary.items()):
            logger.info(f"  {action}: {count} files")

    # Show sample duplicate groups
    if not args.quiet:
        show_sample_groups(result, logger)

    logger.info("=" * 60)


def show_sample_groups(result, logger):
    """Show sample duplicate groups with recommendations."""
    all_groups = result.exact_duplicates + result.similar_duplicates

    if all_groups:
        logger.info("\n📁 Sample Duplicate Groups (showing first 5):")
        for i, group in enumerate(all_groups[:5], 1):
            group_type = (
                "Exact" if group.is_exact else f"Similar ({group.similarity_score:.1%})"
            )
            logger.info(f"\n  Group {i} [{group_type}]: {len(group.files)} files")
            if group.content_type:
                logger.info(f"  Type: {group.content_type.value}")

            for file_path in group.files[:3]:
                logger.info(f"    📄 {file_path.name}")
                if file_path in group.recommendations:
                    rec = group.recommendations[file_path]
                    logger.info(
                        f"       → {rec.action.value} (confidence: {rec.confidence:.1%})"
                    )

            if len(group.files) > 3:
                logger.info(f"    ... and {len(group.files) - 3} more files")

        if len(all_groups) > 5:
            logger.info(f"\n... and {len(all_groups) - 5} more groups")


def save_ml_output(result, output_path: str, logger):
    """Save ML results to file."""
    output_file = Path(output_path)

    try:
        data = result.to_dict()

        if output_file.suffix == ".json":
            with open(output_file, "w") as f:
                json.dump(data, f, indent=2)
        elif output_file.suffix == ".yaml":
            with open(output_file, "w") as f:
                yaml.dump(data, f)
        else:
            # Default to JSON
            with open(output_file, "w") as f:
                json.dump(data, f, indent=2)

        logger.info(f"💾 ML results saved to: {output_file}")
    except Exception as e:
        logger.error(f"Error saving ML output: {e}")


def get_scan_paths(args, config: Dict[str, Any], logger) -> List[Path]:
    """Get list of paths to scan."""
    paths = []

    # From CLI
    if hasattr(args, "root") and args.root:
        if isinstance(args.root, list):
            paths.extend([Path(p) for p in args.root])
        else:
            paths.append(Path(args.root))

    # From config
    if not paths:
        root = config.get("scan", {}).get("root_directory", ".")
        paths.append(Path(root))

    return paths


def show_enabled_features(finder, logger):
    """Display enabled features."""
    features = finder.stats.get("features_enabled", [])
    if features:
        logger.info(f"✅ Enabled features: {', '.join(features)}")
    else:
        logger.info("ℹ️  Running in standard mode (no high-performance features)")


def display_results(result: Dict[str, Any], args, logger):
    """Display scan results."""
    stats = result["stats"]
    duplicate_groups = result["duplicate_groups"]
    near_duplicate_groups = result.get("near_duplicate_groups", [])

    logger.info("\n" + "=" * 60)
    logger.info("SCAN RESULTS")
    logger.info("=" * 60)
    logger.info(f"Files scanned: {stats['files_scanned']}")
    logger.info(f"Scan time: {stats['scan_time']:.2f}s")
    logger.info(f"Throughput: {stats.get('throughput_mbps', 0):.2f} MB/s")
    logger.info(f"Duplicate groups found: {len(duplicate_groups)}")
    logger.info(f"Total duplicates: {stats.get('duplicates_found', 0)}")

    if near_duplicate_groups:
        logger.info(f"Near-duplicate groups: {len(near_duplicate_groups)}")

    # Show duplicate groups (limit to 10 for CLI)
    if duplicate_groups and not args.quiet:
        logger.info("\n📁 Duplicate Groups (showing first 10):")
        for i, group in enumerate(duplicate_groups[:10], 1):
            logger.info(f"\n  Group {i}: {len(group)} files")
            for file_path in group[:5]:  # Show first 5 files per group
                logger.info(f"    - {file_path}")
            if len(group) > 5:
                logger.info(f"    ... and {len(group) - 5} more")

        if len(duplicate_groups) > 10:
            logger.info(f"\n... and {len(duplicate_groups) - 10} more groups")

    logger.info("=" * 60)


def save_output(result: Dict[str, Any], output_path: str, logger):
    """Save results to file."""
    output_file = Path(output_path)

    try:
        # Convert Path objects to strings for JSON serialization
        serializable_result = {
            "duplicate_groups": [
                [str(f) for f in group] for group in result["duplicate_groups"]
            ],
            "near_duplicate_groups": [
                [str(f) for f in group]
                for group in result.get("near_duplicate_groups", [])
            ],
            "stats": result["stats"],
            "config": result.get("config", {}),
        }

        if output_file.suffix == ".json":
            with open(output_file, "w") as f:
                json.dump(serializable_result, f, indent=2)
        elif output_file.suffix == ".yaml":
            with open(output_file, "w") as f:
                yaml.dump(serializable_result, f)
        else:
            # Default to JSON
            with open(output_file, "w") as f:
                json.dump(serializable_result, f, indent=2)

        logger.info(f"💾 Results saved to: {output_file}")
    except Exception as e:
        logger.error(f"Error saving output: {e}")


def display_performance_report(finder, logger):
    """Display detailed performance report."""
    report = finder.get_performance_report()

    logger.info("\n" + "=" * 60)
    logger.info("PERFORMANCE REPORT")
    logger.info("=" * 60)
    logger.info(f"Files/second: {report['performance']['files_per_second']:.2f}")
    logger.info(f"Throughput: {report['performance']['throughput_mbps']:.2f} MB/s")
    logger.info(f"Total time: {report['performance']['scan_time']:.2f}s")
    logger.info(f"\nFeatures enabled: {', '.join(report['features']['enabled'])}")
    logger.info(
        f"High-perf available: {report['features']['high_performance_hashing']}"
    )


def auto_tune_config(args, logger):
    """Auto-tune configuration based on system hardware."""
    try:
        from auto_tuner import AutoTuner

        tuner = AutoTuner(logger)

        # Estimate scan size if possible
        scan_size = None
        if hasattr(args, "root") and args.root:
            # Quick estimate
            scan_size = sum(1 for _ in Path(args.root[0]).rglob("*") if _.is_file())

        config = tuner.tune(scan_size_estimate=scan_size)

        # Apply tuned settings to args
        if not hasattr(args, "algorithm") or args.algorithm is None:
            args.algorithm = config.hash_algorithm
            logger.info(f"  🔧 Hash algorithm: {config.hash_algorithm}")

        if not hasattr(args, "threads") or args.threads is None:
            args.threads = config.num_threads
            logger.info(f"  🔧 Thread count: {config.num_threads}")

        if not hasattr(args, "bloom_filter") or args.bloom_filter is None:
            args.bloom_filter = config.use_bloom_filter
            logger.info(f"  🔧 Bloom filter: {config.use_bloom_filter}")

        if not hasattr(args, "gpu") or args.gpu is None:
            args.gpu = config.use_gpu
            logger.info(f"  🔧 GPU: {config.use_gpu}")

        logger.info(f"\n💡 {config.reason}")

    except ImportError:
        logger.warning("Auto-tuner not available, using defaults")
    except Exception as e:
        logger.error(f"Error during auto-tuning: {e}")


def show_system_profile(logger):
    """Show system hardware profile."""
    try:
        from auto_tuner import SystemProfiler

        profiler = SystemProfiler(logger)
        profile = profiler.profile()

        logger.info("\n" + "=" * 60)
        logger.info("SYSTEM HARDWARE PROFILE")
        logger.info("=" * 60)

        profile_dict = profile.to_dict()
        for key, value in profile_dict.items():
            logger.info(f"  {key}: {value}")

        logger.info("=" * 60)

    except ImportError:
        logger.error("System profiler not available")
    except Exception as e:
        logger.error(f"Error profiling system: {e}")
    logger.info(
        f"Advanced dedup available: {report['features']['advanced_deduplication']}"
    )
    logger.info(f"GPU available: {report['features']['gpu_acceleration']}")
    logger.info("=" * 60)


# Legacy compatibility function (deprecated)
def scan_command(args):
    """Legacy scan command wrapper."""
    import logging

    logger = logging.getLogger(__name__)
    return handle_scan(args, logger)
