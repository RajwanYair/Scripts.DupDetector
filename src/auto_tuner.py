"""
Auto-Tuner and Performance Optimizer
Intelligent system configuration and optimization

Features:
- Auto-detect optimal settings
- Hardware capability detection
- Smart algorithm selection
- Performance profiling
- Resource optimization

Author: Duplicate Detector Team
Version: 3.2.0
"""

import logging
import multiprocessing
import os
import platform
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import psutil

try:
    import GPUtil

    GPU_UTIL_AVAILABLE = True
except ImportError:
    GPU_UTIL_AVAILABLE = False


@dataclass
class SystemProfile:
    """System hardware profile."""

    cpu_count: int
    cpu_freq_mhz: float
    total_memory_gb: float
    available_memory_gb: float
    has_gpu: bool
    gpu_count: int
    platform_system: str
    platform_machine: str

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "cpu_count": self.cpu_count,
            "cpu_freq_mhz": self.cpu_freq_mhz,
            "total_memory_gb": self.total_memory_gb,
            "available_memory_gb": self.available_memory_gb,
            "has_gpu": self.has_gpu,
            "gpu_count": self.gpu_count,
            "platform": f"{self.platform_system} {self.platform_machine}",
        }


@dataclass
class OptimalConfig:
    """Optimal configuration settings."""

    hash_algorithm: str
    num_threads: int
    use_bloom_filter: bool
    use_gpu: bool
    batch_size: int
    use_ml_classify: bool
    use_semantic_similarity: bool
    similarity_threshold: float
    reason: str

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "hash_algorithm": self.hash_algorithm,
            "num_threads": self.num_threads,
            "use_bloom_filter": self.use_bloom_filter,
            "use_gpu": self.use_gpu,
            "batch_size": self.batch_size,
            "ml_classify": self.use_ml_classify,
            "semantic_similarity": self.use_semantic_similarity,
            "similarity_threshold": self.similarity_threshold,
            "optimization_reason": self.reason,
        }


class SystemProfiler:
    """Profile system hardware capabilities."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize system profiler."""
        self.logger = logger or logging.getLogger(__name__)

    def profile(self) -> SystemProfile:
        """
        Profile current system.

        Returns:
            SystemProfile with hardware details
        """
        # CPU information
        cpu_count = multiprocessing.cpu_count()
        try:
            cpu_freq = psutil.cpu_freq()
            cpu_freq_mhz = cpu_freq.current if cpu_freq else 0
        except Exception:
            cpu_freq_mhz = 0

        # Memory information
        memory = psutil.virtual_memory()
        total_memory_gb = memory.total / (1024**3)
        available_memory_gb = memory.available / (1024**3)

        # GPU information
        has_gpu = False
        gpu_count = 0

        if GPU_UTIL_AVAILABLE:
            try:
                gpus = GPUtil.getGPUs()
                gpu_count = len(gpus)
                has_gpu = gpu_count > 0
            except Exception:
                pass

        # Platform information
        platform_system = platform.system()
        platform_machine = platform.machine()

        profile = SystemProfile(
            cpu_count=cpu_count,
            cpu_freq_mhz=cpu_freq_mhz,
            total_memory_gb=total_memory_gb,
            available_memory_gb=available_memory_gb,
            has_gpu=has_gpu,
            gpu_count=gpu_count,
            platform_system=platform_system,
            platform_machine=platform_machine,
        )

        self.logger.info(
            f"System profile: {cpu_count} CPUs, {total_memory_gb:.1f}GB RAM, GPU: {has_gpu}"
        )

        return profile


class AutoTuner:
    """Automatically tune configuration for optimal performance."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize auto-tuner."""
        self.logger = logger or logging.getLogger(__name__)
        self.profiler = SystemProfiler(logger)

    def tune(self, scan_size_estimate: Optional[int] = None) -> OptimalConfig:
        """
        Automatically determine optimal configuration.

        Args:
            scan_size_estimate: Estimated number of files to scan

        Returns:
            OptimalConfig with tuned settings
        """
        profile = self.profiler.profile()

        # Determine hash algorithm
        hash_algorithm = self._select_hash_algorithm(profile)

        # Determine thread count
        num_threads = self._select_thread_count(profile)

        # Bloom filter decision
        use_bloom_filter = self._should_use_bloom_filter(profile, scan_size_estimate)

        # GPU decision
        use_gpu = self._should_use_gpu(profile, scan_size_estimate)

        # Batch size
        batch_size = self._select_batch_size(profile)

        # ML features
        use_ml_classify, use_semantic_similarity, similarity_threshold = self._tune_ml_features(
            profile, scan_size_estimate
        )

        # Generate reason
        reason = self._generate_optimization_reason(
            profile,
            hash_algorithm,
            num_threads,
            use_bloom_filter,
            use_gpu,
            use_ml_classify,
            use_semantic_similarity,
        )

        config = OptimalConfig(
            hash_algorithm=hash_algorithm,
            num_threads=num_threads,
            use_bloom_filter=use_bloom_filter,
            use_gpu=use_gpu,
            batch_size=batch_size,
            use_ml_classify=use_ml_classify,
            use_semantic_similarity=use_semantic_similarity,
            similarity_threshold=similarity_threshold,
            reason=reason,
        )

        self.logger.info(f"Auto-tuned configuration: {hash_algorithm}, {num_threads} threads")

        return config

    def _select_hash_algorithm(self, profile: SystemProfile) -> str:
        """Select optimal hash algorithm."""
        # xxhash3 is fastest on modern CPUs
        if profile.cpu_freq_mhz > 2000:
            return "xxhash"

        # blake3 for good balance
        if profile.cpu_count >= 4:
            return "blake3"

        # SHA256 as fallback
        return "sha256"

    def _select_thread_count(self, profile: SystemProfile) -> int:
        """Select optimal thread count."""
        # Leave 1-2 cores for system
        optimal = max(1, profile.cpu_count - 1)

        # Cap based on memory
        memory_limit = int(profile.available_memory_gb / 0.5)  # ~0.5GB per thread
        optimal = min(optimal, memory_limit)

        return optimal

    def _should_use_bloom_filter(self, profile: SystemProfile, scan_size: Optional[int]) -> bool:
        """Determine if Bloom filter should be used."""
        # Always beneficial for large scans
        if scan_size and scan_size > 10000:
            return True

        # Use if we have enough memory
        if profile.available_memory_gb > 2.0:
            return True

        return False

    def _should_use_gpu(self, profile: SystemProfile, scan_size: Optional[int]) -> bool:
        """Determine if GPU should be used."""
        # Only beneficial for very large files/scans
        if not profile.has_gpu:
            return False

        if scan_size and scan_size < 100:
            return False  # GPU overhead not worth it

        return True

    def _select_batch_size(self, profile: SystemProfile) -> int:
        """Select optimal batch size for processing."""
        # Based on memory
        if profile.available_memory_gb > 8:
            return 1000
        elif profile.available_memory_gb > 4:
            return 500
        else:
            return 100

    def _tune_ml_features(
        self, profile: SystemProfile, scan_size: Optional[int]
    ) -> Tuple[bool, bool, float]:
        """Tune ML feature usage."""
        # ML classification is relatively cheap
        use_ml_classify = profile.available_memory_gb > 1.0

        # Semantic similarity is more expensive
        use_semantic_similarity = False
        if scan_size and scan_size < 5000:
            # Only for smaller scans
            use_semantic_similarity = profile.available_memory_gb > 2.0

        # Stricter threshold for large scans
        similarity_threshold = 0.95 if scan_size and scan_size > 10000 else 0.90

        return use_ml_classify, use_semantic_similarity, similarity_threshold

    def _generate_optimization_reason(
        self,
        profile: SystemProfile,
        hash_algo: str,
        threads: int,
        bloom: bool,
        gpu: bool,
        ml_classify: bool,
        semantic: bool,
    ) -> str:
        """Generate human-readable optimization reason."""
        reasons = []

        reasons.append(f"{hash_algo} selected for {profile.cpu_count}-core CPU")
        reasons.append(
            f"{threads} threads based on {profile.available_memory_gb:.1f}GB available RAM"
        )

        if bloom:
            reasons.append("Bloom filter enabled for large-scale deduplication")

        if gpu:
            reasons.append(f"GPU acceleration enabled ({profile.gpu_count} GPU(s) detected)")

        if ml_classify:
            reasons.append("ML classification enabled")

        if semantic:
            reasons.append("Semantic similarity enabled (small scan size)")

        return "; ".join(reasons)


class PerformanceMonitor:
    """Monitor and report performance metrics."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize performance monitor."""
        self.logger = logger or logging.getLogger(__name__)
        self.start_time = None
        self.metrics = {}

    def start(self):
        """Start monitoring."""
        import time

        self.start_time = time.time()
        self.metrics = {
            "start_cpu_percent": psutil.cpu_percent(interval=0.1),
            "start_memory_mb": psutil.virtual_memory().used / (1024**2),
        }

    def stop(self) -> Dict:
        """
        Stop monitoring and get metrics.

        Returns:
            Performance metrics dictionary
        """
        import time

        if not self.start_time:
            return {}

        duration = time.time() - self.start_time

        self.metrics.update(
            {
                "duration_seconds": duration,
                "end_cpu_percent": psutil.cpu_percent(interval=0.1),
                "end_memory_mb": psutil.virtual_memory().used / (1024**2),
                "peak_memory_mb": self.metrics.get(
                    "peak_memory_mb", psutil.virtual_memory().used / (1024**2)
                ),
            }
        )

        memory_used = self.metrics["end_memory_mb"] - self.metrics["start_memory_mb"]
        self.metrics["memory_used_mb"] = memory_used

        return self.metrics


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Auto-Tuner and Performance Optimizer")
    print("=" * 60)

    # Profile system
    profiler = SystemProfiler()
    profile = profiler.profile()

    print("\n🖥️  System Profile:")
    for key, value in profile.to_dict().items():
        print(f"  {key}: {value}")

    # Auto-tune
    tuner = AutoTuner()
    config = tuner.tune(scan_size_estimate=5000)

    print("\n⚡ Optimized Configuration:")
    for key, value in config.to_dict().items():
        print(f"  {key}: {value}")

    print("\n💡 Optimization Rationale:")
    print(f"  {config.reason}")

    print("\n✨ Features:")
    print("  • Auto-detect hardware capabilities")
    print("  • Smart algorithm selection")
    print("  • Optimal thread count")
    print("  • ML feature tuning")
    print("  • Performance monitoring")

    print("=" * 60)
