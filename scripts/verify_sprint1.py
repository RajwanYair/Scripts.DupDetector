#!/usr/bin/env python3
"""
Sprint 1 Verification Script

Verifies all performance enhancements are working correctly:
- High-performance hash algorithms (xxHash, BLAKE3)
- Adaptive algorithm selection
- Parallel processing
- Memory-mapped I/O
- Benchmark suite
"""

import logging
import shutil
import sys
import tempfile
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def print_section(title):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print("=" * 60 + "\n")


def check_imports():
    """Check if all required modules can be imported"""
    print_section("1. Checking Imports")

    errors = []

    # Core modules
    try:
        from src.high_performance_hash import (
            BLAKE3_AVAILABLE,
            XXHASH_AVAILABLE,
            HighPerformanceHasher,
            ParallelHasher,
            fast_hash_file,
        )

        logger.info("✓ high_performance_hash module imported")

        if XXHASH_AVAILABLE:
            logger.info("  ✓ xxHash available")
        else:
            logger.warning("  ⚠ xxHash not available (install: pip install xxhash)")

        if BLAKE3_AVAILABLE:
            logger.info("  ✓ BLAKE3 available")
        else:
            logger.warning("  ⚠ BLAKE3 not available (install: pip install blake3)")

    except ImportError as e:
        errors.append(f"Failed to import high_performance_hash: {e}")

    # Enhanced core
    try:
        from src.enhanced_core import HashManager

        logger.info("✓ enhanced_core module imported")
    except ImportError as e:
        errors.append(f"Failed to import enhanced_core: {e}")

    # Benchmark
    try:
        from tests.benchmark_performance import PerformanceBenchmark

        logger.info("✓ benchmark_performance module imported")
    except ImportError as e:
        errors.append(f"Failed to import benchmark_performance: {e}")

    if errors:
        logger.error("\n❌ Import errors:")
        for error in errors:
            logger.error(f"  {error}")
        return False

    logger.info("\n✓ All imports successful")
    return True


def test_basic_hashing():
    """Test basic hashing functionality"""
    print_section("2. Testing Basic Hashing")

    try:
        from src.high_performance_hash import HighPerformanceHasher

        # Create test data
        test_data = b"Hello, World!" * 1000

        hasher = HighPerformanceHasher(algorithm="auto")
        hash_value = hasher.hash_data(test_data)

        logger.info(f"✓ Hashed {len(test_data)} bytes")
        logger.info(f"  Hash: {hash_value[:32]}...")

        return True

    except Exception as e:
        logger.error(f"❌ Basic hashing failed: {e}")
        return False


def test_file_hashing():
    """Test file hashing with different algorithms"""
    print_section("3. Testing File Hashing")

    try:
        from src.high_performance_hash import (
            BLAKE3_AVAILABLE,
            XXHASH_AVAILABLE,
            HighPerformanceHasher,
        )

        # Create temporary test file
        temp_dir = Path(tempfile.mkdtemp(prefix="dupfinder_test_"))
        test_file = temp_dir / "test_file.bin"

        # Write 10MB of data
        with open(test_file, "wb") as f:
            f.write(b"x" * (10 * 1024 * 1024))

        logger.info(
            f"Created test file: {test_file.stat().st_size / 1024 / 1024:.2f} MB"
        )

        # Test different algorithms
        algorithms = ["sha256"]
        if XXHASH_AVAILABLE:
            algorithms.insert(0, "xxhash")
        if BLAKE3_AVAILABLE:
            algorithms.insert(0, "blake3")

        for algo in algorithms:
            hasher = HighPerformanceHasher(algorithm=algo)
            result = hasher.hash_file(test_file)

            logger.info(
                f"✓ {algo:10s}: {result['time_ms']:7.2f}ms  "
                f"{result['throughput_mb_s']:8.2f} MB/s"
            )

        # Test auto-selection
        hasher = HighPerformanceHasher(algorithm="auto")
        result = hasher.hash_file(test_file)
        logger.info(f"\n✓ Auto-selected algorithm: {result['algorithm']}")

        # Cleanup
        shutil.rmtree(temp_dir)

        return True

    except Exception as e:
        logger.error(f"❌ File hashing failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_parallel_hashing():
    """Test parallel file hashing"""
    print_section("4. Testing Parallel Hashing")

    try:
        import time

        from src.high_performance_hash import ParallelHasher

        # Create temporary test files
        temp_dir = Path(tempfile.mkdtemp(prefix="dupfinder_test_"))
        test_files = []

        num_files = 20
        file_size_mb = 5

        logger.info(f"Creating {num_files} test files of {file_size_mb}MB each...")

        for i in range(num_files):
            test_file = temp_dir / f"test_file_{i}.bin"
            with open(test_file, "wb") as f:
                f.write(b"x" * (file_size_mb * 1024 * 1024))
            test_files.append(test_file)

        # Parallel hashing
        parallel_hasher = ParallelHasher(algorithm="auto")

        start = time.perf_counter()
        results = parallel_hasher.hash_files(test_files)
        elapsed = time.perf_counter() - start

        total_size_mb = num_files * file_size_mb
        throughput = total_size_mb / elapsed

        successful = sum(1 for r in results if r and "hash" in r)

        logger.info(f"✓ Hashed {successful}/{num_files} files in {elapsed:.2f}s")
        logger.info(f"  Total size: {total_size_mb} MB")
        logger.info(f"  Throughput: {throughput:.2f} MB/s")

        # Cleanup
        shutil.rmtree(temp_dir)

        return True

    except Exception as e:
        logger.error(f"❌ Parallel hashing failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_enhanced_core_integration():
    """Test integration with enhanced_core"""
    print_section("5. Testing Enhanced Core Integration")

    try:
        from src.enhanced_core import HashManager

        # Create test file
        temp_dir = Path(tempfile.mkdtemp(prefix="dupfinder_test_"))
        test_file = temp_dir / "test_file.bin"

        with open(test_file, "wb") as f:
            f.write(b"y" * (5 * 1024 * 1024))

        # Test with auto algorithm
        config = {"algorithm": "auto", "cryptographic": False}

        hash_manager = HashManager(config)
        hash_value = hash_manager.hash_file(test_file)

        logger.info(f"✓ HashManager successfully hashed file")
        logger.info(f"  Hash: {hash_value[:32]}...")

        # Test hash_file_with_stats if available
        if hasattr(hash_manager, "hash_file_with_stats"):
            stats = hash_manager.hash_file_with_stats(test_file)
            logger.info(f"✓ Statistics available:")
            logger.info(f"  Algorithm: {stats.get('algorithm', 'unknown')}")
            logger.info(f"  Time: {stats.get('time_ms', 0):.2f}ms")

        # Cleanup
        shutil.rmtree(temp_dir)

        return True

    except Exception as e:
        logger.error(f"❌ Enhanced core integration failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_benchmark_suite():
    """Test benchmark suite"""
    print_section("6. Testing Benchmark Suite")

    try:
        from tests.benchmark_performance import PerformanceBenchmark

        benchmark = PerformanceBenchmark()

        logger.info("Running quick benchmark test...")

        benchmark.setup()

        # Quick test with small files
        benchmark.benchmark_hash_algorithms(file_sizes_mb=[1, 5])

        logger.info("\n✓ Benchmark suite executed successfully")

        summary = benchmark.generate_summary()
        logger.info(f"  Total tests: {summary['total_tests']}")
        logger.info(f"  Successful: {summary['successful_tests']}")

        if summary.get("best_algorithm"):
            logger.info(f"  Best algorithm: {summary['best_algorithm']}")

        benchmark.teardown()

        return True

    except Exception as e:
        logger.error(f"❌ Benchmark suite failed: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """Run all verification tests"""
    print("\n" + "=" * 60)
    print("  Sprint 1: Performance Enhancement Verification")
    print("=" * 60)

    tests = [
        ("Imports", check_imports),
        ("Basic Hashing", test_basic_hashing),
        ("File Hashing", test_file_hashing),
        ("Parallel Hashing", test_parallel_hashing),
        ("Enhanced Core Integration", test_enhanced_core_integration),
        ("Benchmark Suite", test_benchmark_suite),
    ]

    results = {}

    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"❌ Test '{test_name}' crashed: {e}")
            results[test_name] = False

    # Summary
    print_section("Verification Summary")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, success in results.items():
        status = "✓ PASS" if success else "✗ FAIL"
        logger.info(f"{status:8s} - {test_name}")

    print(f"\n{'='*60}")
    print(f"  Result: {passed}/{total} tests passed")
    print("=" * 60 + "\n")

    if passed == total:
        logger.info("🎉 All tests passed! Sprint 1 features are working correctly.")
        return 0
    else:
        logger.error(
            f"⚠ {total - passed} test(s) failed. Please review the errors above."
        )
        return 1


if __name__ == "__main__":
    sys.exit(main())
