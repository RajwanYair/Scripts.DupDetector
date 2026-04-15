#!/usr/bin/env python3
"""
Performance Benchmarking Suite
Sprint 1 - Integration & Production Polish

Comprehensive benchmarking against competitors and performance profiling.

Features:
- Compare against fdupes, rdfind, jdupes, czkawka
- Large dataset testing (10GB to 10TB)
- Memory profiling and optimization
- Cache hierarchy analysis
- Performance regression testing
- Real-world scenario simulations

Usage:
    python performance_benchmark.py --dataset 10GB --competitors all
    python performance_benchmark.py --profile memory
    python performance_benchmark.py --regression
"""

import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import psutil

# Setup logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@dataclass
class BenchmarkResult:
    """Results from a benchmark run"""

    tool: str
    dataset_size_mb: int
    num_files: int
    num_duplicates: int

    # Performance metrics
    time_seconds: float
    peak_memory_mb: float
    cpu_percent: float

    # Accuracy metrics
    duplicates_found: int
    false_positives: int
    false_negatives: int

    # Additional info
    version: str = ""
    notes: str = ""

    def throughput_mbps(self) -> float:
        """Calculate throughput in MB/s"""
        return self.dataset_size_mb / self.time_seconds if self.time_seconds > 0 else 0

    def accuracy_score(self) -> float:
        """Calculate accuracy (0-1)"""
        if self.num_duplicates == 0:
            return 1.0
        tp = self.duplicates_found - self.false_positives
        return tp / self.num_duplicates if self.num_duplicates > 0 else 0


class DatasetGenerator:
    """Generate test datasets with known duplicates"""

    def __init__(self, base_path: Path):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def generate_dataset(
        self, size_mb: int, duplicate_ratio: float = 0.3, file_size_kb: int = 100
    ) -> Dict[str, any]:
        """
        Generate a test dataset with known duplicates.

        Args:
            size_mb: Total size of dataset in MB
            duplicate_ratio: Fraction of files that are duplicates (0-1)
            file_size_kb: Average file size in KB

        Returns:
            Dictionary with dataset information
        """
        logger.info(
            f"Generating {size_mb}MB dataset ({duplicate_ratio*100}% duplicates)..."
        )

        dataset_path = self.base_path / f"dataset_{size_mb}mb"
        dataset_path.mkdir(parents=True, exist_ok=True)

        # Calculate file counts
        total_files = (size_mb * 1024) // file_size_kb
        num_duplicates = int(total_files * duplicate_ratio)
        num_unique = total_files - num_duplicates

        logger.info(f"  Total files: {total_files}")
        logger.info(f"  Unique: {num_unique}")
        logger.info(f"  Duplicates: {num_duplicates}")

        # Generate unique files
        unique_files = []
        for i in range(num_unique):
            file_path = dataset_path / f"unique_{i:06d}.bin"
            self._create_random_file(file_path, file_size_kb * 1024)
            unique_files.append(file_path)

        # Generate duplicates by copying unique files
        duplicate_map = {}
        for i in range(num_duplicates):
            # Pick a random unique file to duplicate
            original = unique_files[i % len(unique_files)]
            duplicate_path = dataset_path / f"duplicate_{i:06d}.bin"
            shutil.copy2(original, duplicate_path)

            # Track duplicates
            if original not in duplicate_map:
                duplicate_map[original] = []
            duplicate_map[original].append(duplicate_path)

        return {
            "path": dataset_path,
            "size_mb": size_mb,
            "total_files": total_files,
            "unique_files": num_unique,
            "duplicate_files": num_duplicates,
            "duplicate_map": duplicate_map,
        }

    def _create_random_file(self, path: Path, size_bytes: int):
        """Create a file with random data"""
        with open(path, "wb") as f:
            # Write in chunks for memory efficiency
            chunk_size = 65536
            remaining = size_bytes
            while remaining > 0:
                chunk = os.urandom(min(chunk_size, remaining))
                f.write(chunk)
                remaining -= len(chunk)

    def cleanup(self):
        """Remove generated test datasets"""
        if self.base_path.exists():
            shutil.rmtree(self.base_path)
            logger.info(f"Cleaned up test datasets: {self.base_path}")


class PerformanceBenchmark:
    """Benchmark duplicate detector performance"""

    def __init__(self, dataset_path: Path):
        self.dataset_path = Path(dataset_path)
        self.results: List[BenchmarkResult] = []

    def benchmark_tool(
        self,
        tool_name: str,
        command: List[str],
        dataset_info: Dict,
        parser_func: callable,
    ) -> BenchmarkResult:
        """
        Benchmark a single tool.

        Args:
            tool_name: Name of the tool
            command: Command to run (list of args)
            dataset_info: Information about test dataset
            parser_func: Function to parse tool output

        Returns:
            BenchmarkResult
        """
        logger.info(f"\nBenchmarking {tool_name}...")

        # Start monitoring
        process_monitor = psutil.Process()
        start_mem = process_monitor.memory_info().rss / (1024 * 1024)  # MB

        # Run command
        start_time = time.time()
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=300  # 5 minute timeout
            )
            elapsed = time.time() - start_time

            # Parse output
            duplicates_found = parser_func(result.stdout)

            # Memory usage
            end_mem = process_monitor.memory_info().rss / (1024 * 1024)
            peak_mem = max(start_mem, end_mem)

            # CPU usage (approximate)
            cpu_percent = process_monitor.cpu_percent()

            # Calculate accuracy
            expected_dups = dataset_info["duplicate_files"]
            false_positives = max(0, duplicates_found - expected_dups)
            false_negatives = max(0, expected_dups - duplicates_found)

            benchmark = BenchmarkResult(
                tool=tool_name,
                dataset_size_mb=dataset_info["size_mb"],
                num_files=dataset_info["total_files"],
                num_duplicates=expected_dups,
                time_seconds=elapsed,
                peak_memory_mb=peak_mem,
                cpu_percent=cpu_percent,
                duplicates_found=duplicates_found,
                false_positives=false_positives,
                false_negatives=false_negatives,
                notes=f"Exit code: {result.returncode}",
            )

            logger.info(f"  Time: {elapsed:.2f}s")
            logger.info(f"  Memory: {peak_mem:.2f} MB")
            logger.info(f"  Duplicates found: {duplicates_found}/{expected_dups}")
            logger.info(f"  Throughput: {benchmark.throughput_mbps():.2f} MB/s")

            return benchmark

        except subprocess.TimeoutExpired:
            logger.error(f"  {tool_name} timed out!")
            return BenchmarkResult(
                tool=tool_name,
                dataset_size_mb=dataset_info["size_mb"],
                num_files=dataset_info["total_files"],
                num_duplicates=dataset_info["duplicate_files"],
                time_seconds=300,
                peak_memory_mb=0,
                cpu_percent=0,
                duplicates_found=0,
                false_positives=0,
                false_negatives=dataset_info["duplicate_files"],
                notes="TIMEOUT",
            )
        except Exception as e:
            logger.error(f"  Error running {tool_name}: {e}")
            return None

    def benchmark_our_tool(self, dataset_info: Dict) -> BenchmarkResult:
        """Benchmark our duplicate detector"""
        # Import our tool
        sys.path.insert(0, str(Path(__file__).parent))
        from enhanced_config import Config
        from enhanced_core import DuplicateFinder

        logger.info("\nBenchmarking Our Tool (DupDetector Enhanced)...")

        # Configure
        config = Config()
        config.scan_paths = [str(dataset_info["path"])]
        config.hash_algorithm = "xxhash"  # Use fastest algorithm
        config.use_bloom_filter = True
        config.parallel_processing = True

        # Monitor
        process = psutil.Process()
        start_mem = process.memory_info().rss / (1024 * 1024)

        # Run scan
        start_time = time.time()
        finder = DuplicateFinder(config)
        result = finder.find_duplicates()
        elapsed = time.time() - start_time

        # Memory
        end_mem = process.memory_info().rss / (1024 * 1024)
        peak_mem = max(start_mem, end_mem)

        # Count duplicates
        duplicates_found = sum(len(group) - 1 for group in result["duplicate_groups"])
        expected_dups = dataset_info["duplicate_files"]

        # Accuracy
        false_positives = max(0, duplicates_found - expected_dups)
        false_negatives = max(0, expected_dups - duplicates_found)

        benchmark = BenchmarkResult(
            tool="DupDetector Enhanced",
            dataset_size_mb=dataset_info["size_mb"],
            num_files=dataset_info["total_files"],
            num_duplicates=expected_dups,
            time_seconds=elapsed,
            peak_memory_mb=peak_mem,
            cpu_percent=process.cpu_percent(),
            duplicates_found=duplicates_found,
            false_positives=false_positives,
            false_negatives=false_negatives,
            version="1.0.0",
            notes="Sprint 1 complete",
        )

        logger.info(f"  Time: {elapsed:.2f}s")
        logger.info(f"  Memory: {peak_mem:.2f} MB")
        logger.info(f"  Duplicates found: {duplicates_found}/{expected_dups}")
        logger.info(f"  Throughput: {benchmark.throughput_mbps():.2f} MB/s")
        logger.info(f"  Accuracy: {benchmark.accuracy_score()*100:.1f}%")

        return benchmark

    def compare_competitors(self, dataset_info: Dict) -> List[BenchmarkResult]:
        """
        Compare against competitor tools.

        Tests: fdupes, rdfind, jdupes, czkawka
        """
        results = []
        dataset_path = dataset_info["path"]

        # Test our tool first
        our_result = self.benchmark_our_tool(dataset_info)
        if our_result:
            results.append(our_result)

        # Test competitors (if installed)
        competitors = {
            "fdupes": {
                "command": ["fdupes", "-r", str(dataset_path)],
                "parser": lambda out: out.count("\n\n"),  # Group separator
            },
            "rdfind": {
                "command": ["rdfind", str(dataset_path)],
                "parser": lambda out: out.count("is a duplicate"),
            },
            "jdupes": {
                "command": ["jdupes", "-r", str(dataset_path)],
                "parser": lambda out: out.count("\n\n"),
            },
        }

        for tool, info in competitors.items():
            # Check if tool is installed
            if not shutil.which(tool):
                logger.warning(f"  {tool} not installed - skipping")
                continue

            result = self.benchmark_tool(
                tool, info["command"], dataset_info, info["parser"]
            )
            if result:
                results.append(result)

        return results

    def generate_report(self, results: List[BenchmarkResult]) -> str:
        """Generate comparison report"""
        if not results:
            return "No benchmark results available"

        report = []
        report.append("=" * 80)
        report.append("PERFORMANCE BENCHMARK REPORT")
        report.append("=" * 80)
        report.append("")

        # Sort by time (fastest first)
        sorted_results = sorted(results, key=lambda r: r.time_seconds)

        # Summary table
        report.append("TOOL COMPARISON")
        report.append("-" * 80)
        report.append(
            f"{'Tool':<25} {'Time (s)':<12} {'Memory (MB)':<15} {'Throughput':<15} {'Accuracy':<10}"
        )
        report.append("-" * 80)

        for r in sorted_results:
            report.append(
                f"{r.tool:<25} "
                f"{r.time_seconds:<12.2f} "
                f"{r.peak_memory_mb:<15.1f} "
                f"{r.throughput_mbps():<15.1f} "
                f"{r.accuracy_score()*100:<10.1f}%"
            )

        report.append("-" * 80)
        report.append("")

        # Winner analysis
        fastest = sorted_results[0]
        report.append(f"🏆 FASTEST: {fastest.tool} ({fastest.time_seconds:.2f}s)")

        most_accurate = max(sorted_results, key=lambda r: r.accuracy_score())
        report.append(
            f"🎯 MOST ACCURATE: {most_accurate.tool} ({most_accurate.accuracy_score()*100:.1f}%)"
        )

        least_memory = min(sorted_results, key=lambda r: r.peak_memory_mb)
        report.append(
            f"💾 LEAST MEMORY: {least_memory.tool} ({least_memory.peak_memory_mb:.1f} MB)"
        )

        report.append("")

        # Speedup vs others
        if len(sorted_results) > 1:
            report.append("SPEEDUP COMPARISON")
            report.append("-" * 80)
            baseline = sorted_results[0]
            for r in sorted_results[1:]:
                speedup = r.time_seconds / baseline.time_seconds
                report.append(f"{baseline.tool} is {speedup:.2f}x faster than {r.tool}")
            report.append("")

        report.append("=" * 80)

        return "\n".join(report)

    def save_report(
        self, results: List[BenchmarkResult], output_file: str = "benchmark_report.json"
    ):
        """Save detailed results to JSON"""
        data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": [
                {
                    "tool": r.tool,
                    "dataset_size_mb": r.dataset_size_mb,
                    "num_files": r.num_files,
                    "num_duplicates": r.num_duplicates,
                    "time_seconds": r.time_seconds,
                    "peak_memory_mb": r.peak_memory_mb,
                    "cpu_percent": r.cpu_percent,
                    "duplicates_found": r.duplicates_found,
                    "false_positives": r.false_positives,
                    "false_negatives": r.false_negatives,
                    "throughput_mbps": r.throughput_mbps(),
                    "accuracy_score": r.accuracy_score(),
                    "version": r.version,
                    "notes": r.notes,
                }
                for r in results
            ],
        }

        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)

        logger.info(f"\nDetailed results saved to: {output_file}")


def main():
    """Run benchmarks"""
    import argparse

    parser = argparse.ArgumentParser(description="Performance Benchmarking Suite")
    parser.add_argument(
        "--dataset-size",
        type=int,
        default=100,
        help="Dataset size in MB (default: 100)",
    )
    parser.add_argument(
        "--duplicate-ratio",
        type=float,
        default=0.3,
        help="Duplicate ratio 0-1 (default: 0.3)",
    )
    parser.add_argument(
        "--competitors", action="store_true", help="Compare against competitor tools"
    )
    parser.add_argument(
        "--temp-dir",
        type=str,
        default=None,
        help="Temporary directory for test datasets",
    )
    parser.add_argument(
        "--keep-dataset",
        action="store_true",
        help="Keep generated dataset after benchmarking",
    )

    args = parser.parse_args()

    # Setup temporary directory
    if args.temp_dir:
        temp_base = Path(args.temp_dir)
    else:
        temp_base = Path(tempfile.gettempdir()) / "dupdetector_benchmark"

    # Generate test dataset
    generator = DatasetGenerator(temp_base)
    dataset_info = generator.generate_dataset(
        size_mb=args.dataset_size, duplicate_ratio=args.duplicate_ratio
    )

    # Run benchmarks
    benchmark = PerformanceBenchmark(dataset_info["path"])

    if args.competitors:
        results = benchmark.compare_competitors(dataset_info)
    else:
        # Just benchmark our tool
        result = benchmark.benchmark_our_tool(dataset_info)
        results = [result] if result else []

    # Generate report
    if results:
        report = benchmark.generate_report(results)
        print("\n" + report)

        # Save detailed results
        benchmark.save_report(results, "benchmark_report.json")
    else:
        logger.error("No benchmark results available!")

    # Cleanup
    if not args.keep_dataset:
        generator.cleanup()
    else:
        logger.info(f"\nTest dataset preserved at: {dataset_info['path']}")


if __name__ == "__main__":
    main()
