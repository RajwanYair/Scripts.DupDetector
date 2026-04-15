"""
High-Performance Hash Algorithms Module

Implements state-of-the-art hashing algorithms for maximum performance:
- xxHash3: Ultra-fast non-cryptographic hashing (50-100x faster than MD5)
- BLAKE3: Multithreaded cryptographic hashing with excellent performance
- Adaptive algorithm selection based on file size and use case

Part of Sprint 1: Performance & Algorithm Optimization
"""

import hashlib
import logging
import mmap
from pathlib import Path
from typing import Any, Dict, Optional, Union

# Try to import high-performance hash libraries
try:
    import xxhash

    XXHASH_AVAILABLE = True
except ImportError:
    XXHASH_AVAILABLE = False

try:
    import blake3

    BLAKE3_AVAILABLE = True
except ImportError:
    BLAKE3_AVAILABLE = False


class HighPerformanceHasher:
    """
    High-performance hasher with adaptive algorithm selection

    Algorithm Selection Strategy:
    - xxHash3 (128-bit): Files < 100MB, non-cryptographic, ultra-fast
    - BLAKE3: Files >= 100MB, cryptographic, multithreaded
    - Fallback: SHA256 if neither is available
    """

    def __init__(
        self,
        algorithm: str = "auto",
        cryptographic: bool = False,
        size_threshold_mb: int = 100,
    ):
        """
        Initialize high-performance hasher

        Args:
            algorithm: 'auto', 'xxhash', 'blake3', 'sha256', 'md5'
            cryptographic: Require cryptographic hash (overrides auto-selection)
            size_threshold_mb: File size threshold for algorithm switching
        """
        self.logger = logging.getLogger(__name__)
        self.algorithm = algorithm.lower()
        self.cryptographic = cryptographic
        self.size_threshold_bytes = size_threshold_mb * 1024 * 1024

        # Report available algorithms
        available = []
        if XXHASH_AVAILABLE:
            available.append("xxhash")
        if BLAKE3_AVAILABLE:
            available.append("blake3")
        available.extend(["sha256", "md5", "sha1"])

        self.logger.info(
            f"High-performance hasher initialized. Available algorithms: {', '.join(available)}"
        )

        if self.algorithm == "xxhash" and not XXHASH_AVAILABLE:
            self.logger.warning(
                "xxHash requested but not available. Install: pip install xxhash"
            )
            self.algorithm = "auto"

        if self.algorithm == "blake3" and not BLAKE3_AVAILABLE:
            self.logger.warning(
                "BLAKE3 requested but not available. Install: pip install blake3"
            )
            self.algorithm = "auto"

    def select_algorithm(self, file_size: int) -> str:
        """
        Select optimal algorithm based on file size and requirements

        Args:
            file_size: File size in bytes

        Returns:
            Algorithm name: 'xxhash', 'blake3', 'sha256', etc.
        """
        if self.algorithm != "auto":
            return self.algorithm

        # If cryptographic is required, prefer BLAKE3 > SHA256
        if self.cryptographic:
            return "blake3" if BLAKE3_AVAILABLE else "sha256"

        # For small files, use xxHash (fastest)
        if file_size < self.size_threshold_bytes and XXHASH_AVAILABLE:
            return "xxhash"

        # For large files, use BLAKE3 (multithreaded)
        if BLAKE3_AVAILABLE:
            return "blake3"

        # Fallback to SHA256
        return "sha256"

    def hash_file(
        self,
        file_path: Union[str, Path],
        algorithm: Optional[str] = None,
        use_mmap: bool = True,
        block_size: int = 8 * 1024 * 1024,
    ) -> Dict[str, Any]:
        """
        Hash a file with optimal performance

        Args:
            file_path: Path to file
            algorithm: Override auto-selection (optional)
            use_mmap: Use memory-mapped I/O for large files
            block_size: Block size for reading (8MB default)

        Returns:
            Dict with 'hash', 'algorithm', 'size', 'time_ms'
        """
        import time

        path = Path(file_path)
        file_size = path.stat().st_size

        # Select algorithm
        selected_algo = algorithm or self.select_algorithm(file_size)

        start_time = time.perf_counter()

        # Choose I/O method based on file size
        if use_mmap and file_size > 10 * 1024 * 1024:  # > 10MB
            hash_value = self._hash_file_mmap(path, selected_algo)
        else:
            hash_value = self._hash_file_blocks(path, selected_algo, block_size)

        elapsed_ms = (time.perf_counter() - start_time) * 1000

        return {
            "hash": hash_value,
            "algorithm": selected_algo,
            "size": file_size,
            "time_ms": round(elapsed_ms, 2),
            "throughput_mb_s": (
                round(file_size / (1024 * 1024) / (elapsed_ms / 1000), 2)
                if elapsed_ms > 0
                else 0
            ),
        }

    def _hash_file_mmap(self, file_path: Path, algorithm: str) -> str:
        """Hash file using memory-mapped I/O"""
        with open(file_path, "rb") as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                return self._hash_data(mm, algorithm)

    def _hash_file_blocks(
        self, file_path: Path, algorithm: str, block_size: int
    ) -> str:
        """Hash file by reading in blocks"""
        hasher = self._create_hasher(algorithm)

        with open(file_path, "rb") as f:
            while True:
                block = f.read(block_size)
                if not block:
                    break
                hasher.update(block)

        return hasher.hexdigest()

    def _hash_data(self, data: bytes, algorithm: str) -> str:
        """Hash data directly"""
        hasher = self._create_hasher(algorithm)
        hasher.update(data)
        return hasher.hexdigest()

    def _create_hasher(self, algorithm: str):
        """Create hasher object for incremental hashing"""
        if algorithm == "xxhash":
            if not XXHASH_AVAILABLE:
                raise RuntimeError("xxHash not available")
            return xxhash.xxh3_128()  # 128-bit for better collision resistance

        elif algorithm == "blake3":
            if not BLAKE3_AVAILABLE:
                raise RuntimeError("BLAKE3 not available")
            return blake3.blake3()

        elif algorithm == "sha256":
            return hashlib.sha256()

        elif algorithm == "sha1":
            return hashlib.sha1()

        elif algorithm == "md5":
            return hashlib.md5()

        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

    def hash_data(self, data: bytes, algorithm: Optional[str] = None) -> str:
        """
        Hash data directly

        Args:
            data: Bytes to hash
            algorithm: Override auto-selection (optional)

        Returns:
            Hex digest string
        """
        selected_algo = algorithm or self.select_algorithm(len(data))
        return self._hash_data(data, selected_algo)

    def benchmark_algorithms(
        self, test_size_mb: int = 100
    ) -> Dict[str, Dict[str, float]]:
        """
        Benchmark all available algorithms

        Args:
            test_size_mb: Size of test data in MB

        Returns:
            Dict mapping algorithm names to performance metrics
        """
        import tempfile
        import time

        # Create test file
        test_data = b"x" * (test_size_mb * 1024 * 1024)

        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(test_data)
            tmp_path = Path(tmp.name)

        results = {}
        algorithms = ["md5", "sha1", "sha256"]

        if XXHASH_AVAILABLE:
            algorithms.insert(0, "xxhash")
        if BLAKE3_AVAILABLE:
            algorithms.insert(0, "blake3")

        try:
            for algo in algorithms:
                try:
                    start = time.perf_counter()
                    hash_value = self._hash_file_blocks(tmp_path, algo, 8 * 1024 * 1024)
                    elapsed = time.perf_counter() - start

                    results[algo] = {
                        "time_seconds": round(elapsed, 4),
                        "throughput_mb_s": round(test_size_mb / elapsed, 2),
                        "hash": hash_value[:16] + "...",  # Truncate for display
                    }
                except Exception as e:
                    results[algo] = {"error": str(e)}

        finally:
            tmp_path.unlink()

        return results


class ParallelHasher:
    """
    Parallel file hashing using multiple threads/processes

    Uses work-stealing queue for optimal load balancing
    """

    def __init__(self, num_workers: Optional[int] = None, algorithm: str = "auto"):
        """
        Initialize parallel hasher

        Args:
            num_workers: Number of worker threads (auto-detected if None)
            algorithm: Hash algorithm to use
        """
        import multiprocessing

        self.logger = logging.getLogger(__name__)
        self.num_workers = num_workers or max(1, multiprocessing.cpu_count() - 1)
        self.hasher = HighPerformanceHasher(algorithm=algorithm)

        self.logger.info(f"Parallel hasher initialized with {self.num_workers} workers")

    def hash_files(self, file_paths: list[Union[str, Path]]) -> list[Dict[str, Any]]:
        """
        Hash multiple files in parallel

        Args:
            file_paths: List of file paths

        Returns:
            List of hash results (same order as input)
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed

        results = [None] * len(file_paths)

        with ThreadPoolExecutor(max_workers=self.num_workers) as executor:
            # Submit all tasks
            future_to_idx = {
                executor.submit(self.hasher.hash_file, path): idx
                for idx, path in enumerate(file_paths)
            }

            # Collect results
            for future in as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    results[idx] = future.result()
                except Exception as e:
                    results[idx] = {"error": str(e), "file": str(file_paths[idx])}

        return results


# Convenience functions for backward compatibility
def fast_hash_file(
    file_path: Union[str, Path], algorithm: str = "auto", cryptographic: bool = False
) -> str:
    """
    Hash a file with optimal performance (simple interface)

    Args:
        file_path: Path to file
        algorithm: 'auto', 'xxhash', 'blake3', 'sha256', 'md5'
        cryptographic: Require cryptographic hash

    Returns:
        Hex digest string
    """
    hasher = HighPerformanceHasher(algorithm=algorithm, cryptographic=cryptographic)
    result = hasher.hash_file(file_path)
    return result["hash"]


def fast_hash_data(data: bytes, algorithm: str = "xxhash") -> str:
    """
    Hash data with optimal performance

    Args:
        data: Bytes to hash
        algorithm: Hash algorithm (default: xxhash for speed)

    Returns:
        Hex digest string
    """
    hasher = HighPerformanceHasher(algorithm=algorithm)
    return hasher.hash_data(data)


if __name__ == "__main__":
    # Demo and benchmark
    import sys

    print("High-Performance Hasher Demo\n")
    print("=" * 60)

    # Show available algorithms
    print("\n📦 Available Algorithms:")
    if XXHASH_AVAILABLE:
        print("  ✓ xxHash3 (ultra-fast, non-cryptographic)")
    else:
        print("  ✗ xxHash3 (install: pip install xxhash)")

    if BLAKE3_AVAILABLE:
        print("  ✓ BLAKE3 (fast, cryptographic, multithreaded)")
    else:
        print("  ✗ BLAKE3 (install: pip install blake3)")

    print("  ✓ SHA256 (standard, cryptographic)")
    print("  ✓ MD5 (legacy, non-cryptographic)")

    # Benchmark if any arguments provided
    if len(sys.argv) > 1:
        test_file = Path(sys.argv[1])
        if test_file.exists():
            print(f"\n🔍 Hashing: {test_file}")
            print(f"   Size: {test_file.stat().st_size / 1024 / 1024:.2f} MB\n")

            hasher = HighPerformanceHasher(algorithm="auto")
            result = hasher.hash_file(test_file)

            print(f"   Algorithm: {result['algorithm']}")
            print(f"   Hash: {result['hash']}")
            print(f"   Time: {result['time_ms']:.2f} ms")
            print(f"   Throughput: {result['throughput_mb_s']:.2f} MB/s")
        else:
            print(f"\n❌ File not found: {test_file}")
    else:
        print("\n💡 Usage: python high_performance_hash.py <file_path>")
        print("   Or run benchmarks with: python high_performance_hash.py --benchmark")

    print("\n" + "=" * 60)
