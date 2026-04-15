"""
Comprehensive Performance Benchmark Suite

Tests and benchmarks for duplicate detection performance:
- Hashing algorithm performance
- File I/O optimization
- Memory usage profiling
- Scalability testing
- Regression detection

Part of Sprint 1: Performance & Algorithm Optimization
"""

import json
import logging
import os
import shutil
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import psutil

# Try to import pytest-benchmark
try:
    import pytest

    PYTEST_AVAILABLE = True
except ImportError:
    PYTEST_AVAILABLE = False

from enhanced_core import HashManager

# Import our modules
from high_performance_hash import (
    BLAKE3_AVAILABLE,
    XXHASH_AVAILABLE,
    HighPerformanceHasher,
    ParallelHasher,
)


@dataclass
class BenchmarkResult:
    """Benchmark result data"""

    test_name: str
    algorithm: str
    file_size_mb: float
    time_seconds: float
    throughput_mb_s: float
    memory_mb: float
    cpu_percent: float
    timestamp: str
    success: bool
    error: Optional[str] = None


class PerformanceBenchmark:
    """Comprehensive performance benchmark suite"""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize benchmark suite

        Args:
            output_dir: Directory for benchmark results (auto-created)
        """
        self.logger = logging.getLogger(__name__)
        self.output_dir = output_dir or Path("benchmark_results")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.results: List[BenchmarkResult] = []
        self.temp_dir = None

        logging.basicConfig(
            level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
        )

    def setup(self):
        """Setup test environment"""
        self.temp_dir = tempfile.mkdtemp(prefix="dupfinder_benchmark_")
        self.logger.info(f"Benchmark temp directory: {self.temp_dir}")

    def teardown(self):
        """Cleanup test environment"""
        if self.temp_dir and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
            self.logger.info("Cleaned up benchmark temp directory")

    def create_test_file(self, size_mb: int, pattern: str = "random") -> Path:
        """
        Create a test file

        Args:
            size_mb: File size in megabytes
            pattern: 'random', 'zeros', 'sequential', 'text'

        Returns:
            Path to created file
        """
        file_path = Path(self.temp_dir) / f"test_{size_mb}mb_{pattern}.bin"

        chunk_size = 1024 * 1024  # 1MB chunks

        with open(file_path, "wb") as f:
            for _ in range(size_mb):
                if pattern == "random":
                    data = os.urandom(chunk_size)
                elif pattern == "zeros":
                    data = b"\x00" * chunk_size
                elif pattern == "sequential":
                    data = bytes(range(256)) * (chunk_size // 256)
                elif pattern == "text":
                    data = (
                        b"The quick brown fox jumps over the lazy dog. "
                        * (chunk_size // 45)
                    )[:chunk_size]
                else:
                    data = os.urandom(chunk_size)

                f.write(data)

        return file_path

    def measure_performance(
        self, func, *args, test_name: str = "test", **kwargs
    ) -> BenchmarkResult:
        """
        Measure performance of a function

        Args:
            func: Function to benchmark
            *args: Function arguments
            test_name: Name of the test
            **kwargs: Function keyword arguments

        Returns:
            BenchmarkResult object
        """
        process = psutil.Process()

        # Get initial memory
        initial_memory = process.memory_info().rss / 1024 / 1024

        # Warm up
        try:
            func(*args, **kwargs)
        except:
            pass

        # Actual measurement
        start_time = time.perf_counter()
        cpu_start = process.cpu_percent()

        success = True
        error = None
        result_data = None

        try:
            result_data = func(*args, **kwargs)
        except Exception as e:
            success = False
            error = str(e)
            self.logger.error(f"Error in {test_name}: {e}")

        elapsed = time.perf_counter() - start_time
        cpu_end = process.cpu_percent()
        final_memory = process.memory_info().rss / 1024 / 1024

        # Extract file size if available
        file_size_mb = 0
        algorithm = "unknown"

        if result_data and isinstance(result_data, dict):
            file_size_mb = result_data.get("size", 0) / 1024 / 1024
            algorithm = result_data.get("algorithm", "unknown")

        result = BenchmarkResult(
            test_name=test_name,
            algorithm=algorithm,
            file_size_mb=round(file_size_mb, 2),
            time_seconds=round(elapsed, 4),
            throughput_mb_s=round(file_size_mb / elapsed if elapsed > 0 else 0, 2),
            memory_mb=round(final_memory - initial_memory, 2),
            cpu_percent=round((cpu_start + cpu_end) / 2, 2),
            timestamp=datetime.now().isoformat(),
            success=success,
            error=error,
        )

        self.results.append(result)
        return result

    def benchmark_hash_algorithms(self, file_sizes_mb: List[int] = [1, 10, 100, 500]):
        """
        Benchmark different hash algorithms

        Args:
            file_sizes_mb: List of file sizes to test
        """
        self.logger.info("=" * 60)
        self.logger.info("BENCHMARK: Hash Algorithms")
        self.logger.info("=" * 60)

        algorithms = ["md5", "sha1", "sha256"]
        if XXHASH_AVAILABLE:
            algorithms.insert(0, "xxhash")
        if BLAKE3_AVAILABLE:
            algorithms.insert(0, "blake3")

        for size_mb in file_sizes_mb:
            self.logger.info(f"\nTesting {size_mb}MB file...")

            # Create test file
            test_file = self.create_test_file(size_mb, "random")

            for algo in algorithms:
                hasher = HighPerformanceHasher(algorithm=algo)

                result = self.measure_performance(
                    hasher.hash_file, test_file, test_name=f"hash_{algo}_{size_mb}mb"
                )

                self.logger.info(
                    f"  {algo:10s}: {result.time_seconds:7.3f}s  "
                    f"{result.throughput_mb_s:8.2f} MB/s  "
                    f"Memory: {result.memory_mb:6.2f} MB"
                )

            # Clean up test file
            test_file.unlink()

    def benchmark_parallel_hashing(self, num_files: int = 100, file_size_mb: int = 10):
        """
        Benchmark parallel vs sequential hashing

        Args:
            num_files: Number of files to hash
            file_size_mb: Size of each file
        """
        self.logger.info("\n" + "=" * 60)
        self.logger.info("BENCHMARK: Parallel vs Sequential Hashing")
        self.logger.info("=" * 60)

        # Create test files
        self.logger.info(
            f"\nCreating {num_files} test files of {file_size_mb}MB each..."
        )
        test_files = []
        for i in range(num_files):
            test_file = self.create_test_file(file_size_mb, "random")
            test_files.append(test_file)

        total_size_mb = num_files * file_size_mb

        # Sequential hashing
        self.logger.info(f"\nSequential hashing ({total_size_mb}MB total)...")
        hasher = HighPerformanceHasher(algorithm="auto")

        start = time.perf_counter()
        for test_file in test_files:
            hasher.hash_file(test_file)
        sequential_time = time.perf_counter() - start

        self.logger.info(
            f"  Time: {sequential_time:.3f}s  "
            f"Throughput: {total_size_mb / sequential_time:.2f} MB/s"
        )

        # Parallel hashing
        self.logger.info(f"\nParallel hashing ({total_size_mb}MB total)...")
        parallel_hasher = ParallelHasher(algorithm="auto")

        start = time.perf_counter()
        parallel_hasher.hash_files(test_files)
        parallel_time = time.perf_counter() - start

        speedup = sequential_time / parallel_time

        self.logger.info(
            f"  Time: {parallel_time:.3f}s  "
            f"Throughput: {total_size_mb / parallel_time:.2f} MB/s  "
            f"Speedup: {speedup:.2f}x"
        )

        # Clean up
        for test_file in test_files:
            test_file.unlink()

    def benchmark_memory_mapped_io(self, file_sizes_mb: List[int] = [10, 100, 500]):
        """
        Benchmark memory-mapped I/O vs block reading

        Args:
            file_sizes_mb: List of file sizes to test
        """
        self.logger.info("\n" + "=" * 60)
        self.logger.info("BENCHMARK: Memory-Mapped I/O vs Block Reading")
        self.logger.info("=" * 60)

        hasher = HighPerformanceHasher(
            algorithm="xxhash" if XXHASH_AVAILABLE else "sha256"
        )

        for size_mb in file_sizes_mb:
            self.logger.info(f"\nTesting {size_mb}MB file...")

            test_file = self.create_test_file(size_mb, "random")

            # With mmap
            result_mmap = self.measure_performance(
                hasher.hash_file,
                test_file,
                use_mmap=True,
                test_name=f"mmap_{size_mb}mb",
            )

            # Without mmap (block reading)
            result_blocks = self.measure_performance(
                hasher.hash_file,
                test_file,
                use_mmap=False,
                test_name=f"blocks_{size_mb}mb",
            )

            speedup = result_blocks.time_seconds / result_mmap.time_seconds

            self.logger.info(
                f"  mmap:   {result_mmap.time_seconds:7.3f}s  "
                f"{result_mmap.throughput_mb_s:8.2f} MB/s"
            )
            self.logger.info(
                f"  blocks: {result_blocks.time_seconds:7.3f}s  "
                f"{result_blocks.throughput_mb_s:8.2f} MB/s"
            )
            self.logger.info(f"  Speedup: {speedup:.2f}x")

            test_file.unlink()

    def benchmark_file_patterns(self, size_mb: int = 100):
        """
        Benchmark hashing different file patterns

        Args:
            size_mb: Size of test files
        """
        self.logger.info("\n" + "=" * 60)
        self.logger.info("BENCHMARK: File Patterns")
        self.logger.info("=" * 60)

        patterns = ["random", "zeros", "sequential", "text"]
        hasher = HighPerformanceHasher(
            algorithm="xxhash" if XXHASH_AVAILABLE else "sha256"
        )

        for pattern in patterns:
            self.logger.info(f"\nTesting {pattern} pattern ({size_mb}MB)...")

            test_file = self.create_test_file(size_mb, pattern)

            result = self.measure_performance(
                hasher.hash_file, test_file, test_name=f"pattern_{pattern}_{size_mb}mb"
            )

            self.logger.info(
                f"  Time: {result.time_seconds:7.3f}s  "
                f"Throughput: {result.throughput_mb_s:8.2f} MB/s"
            )

            test_file.unlink()

    def save_results(self, filename: str = "benchmark_results.json"):
        """Save benchmark results to file"""
        output_file = self.output_dir / filename

        results_dict = [asdict(result) for result in self.results]

        with open(output_file, "w") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "results": results_dict,
                    "summary": self.generate_summary(),
                },
                f,
                indent=2,
            )

        self.logger.info(f"\n✓ Results saved to: {output_file}")

    def generate_summary(self) -> Dict[str, Any]:
        """Generate summary statistics"""
        if not self.results:
            return {}

        total_tests = len(self.results)
        successful_tests = sum(1 for r in self.results if r.success)

        # Average throughput by algorithm
        algo_throughput = {}
        for result in self.results:
            if result.success and result.throughput_mb_s > 0:
                if result.algorithm not in algo_throughput:
                    algo_throughput[result.algorithm] = []
                algo_throughput[result.algorithm].append(result.throughput_mb_s)

        avg_throughput = {
            algo: round(sum(values) / len(values), 2)
            for algo, values in algo_throughput.items()
        }

        return {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": total_tests - successful_tests,
            "average_throughput_by_algorithm": avg_throughput,
            "best_algorithm": (
                max(avg_throughput.items(), key=lambda x: x[1])[0]
                if avg_throughput
                else None
            ),
        }

    def print_summary(self):
        """Print benchmark summary"""
        summary = self.generate_summary()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("BENCHMARK SUMMARY")
        self.logger.info("=" * 60)
        self.logger.info(f"\nTotal Tests: {summary['total_tests']}")
        self.logger.info(f"Successful: {summary['successful_tests']}")
        self.logger.info(f"Failed: {summary['failed_tests']}")

        if summary.get("average_throughput_by_algorithm"):
            self.logger.info("\nAverage Throughput by Algorithm:")
            for algo, throughput in sorted(
                summary["average_throughput_by_algorithm"].items(),
                key=lambda x: x[1],
                reverse=True,
            ):
                self.logger.info(f"  {algo:10s}: {throughput:8.2f} MB/s")

            self.logger.info(f"\nBest Algorithm: {summary['best_algorithm']}")

    def run_all_benchmarks(self):
        """Run all benchmarks"""
        try:
            self.setup()

            self.logger.info("Starting comprehensive benchmark suite...\n")

            # Run benchmarks
            self.benchmark_hash_algorithms(file_sizes_mb=[1, 10, 100])
            self.benchmark_parallel_hashing(num_files=50, file_size_mb=10)
            self.benchmark_memory_mapped_io(file_sizes_mb=[10, 100])
            self.benchmark_file_patterns(size_mb=50)

            # Print and save results
            self.print_summary()
            self.save_results()

        finally:
            self.teardown()


def run_quick_benchmark():
    """Run a quick benchmark for testing"""
    benchmark = PerformanceBenchmark()

    try:
        benchmark.setup()
        benchmark.benchmark_hash_algorithms(file_sizes_mb=[10, 50])
        benchmark.print_summary()
    finally:
        benchmark.teardown()


def run_full_benchmark():
    """Run the full comprehensive benchmark suite"""
    benchmark = PerformanceBenchmark()
    benchmark.run_all_benchmarks()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--full":
        run_full_benchmark()
    else:
        print("Running quick benchmark (use --full for comprehensive suite)...")
        run_quick_benchmark()
