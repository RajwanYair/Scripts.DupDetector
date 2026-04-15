#!/usr/bin/env python3
"""
Integration Tests for Integrated Duplicate Finder
Tests all Sprint 1 feature combinations
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from integrated_finder import (
    ADVANCED_DEDUP_AVAILABLE,
    GPU_AVAILABLE,
    HIGH_PERF_AVAILABLE,
    IntegratedDuplicateFinder,
)


class TestIntegratedFinder(unittest.TestCase):
    """Test integrated duplicate finder with various configurations"""

    def setUp(self):
        """Create test environment"""
        self.test_dir = Path(tempfile.mkdtemp())
        self.config_base = {
            "hashing": {
                "algorithm": "xxhash",
                "parallel_hashing": False,
                "num_threads": 2,
                "use_high_performance": True,
                "adaptive_selection": False,
                "memory_mapped_io": True,
            },
            "advanced_dedup": {
                "use_bloom_filter": False,
                "bloom_filter_size": 1000,
                "use_content_chunking": False,
                "near_duplicate_detection": False,
                "incremental_scan": False,
                "cache_enabled": False,
            },
            "gpu": {
                "enabled": False,
                "backend": "auto",
                "batch_size": 100,
                "prefer_cuda": True,
                "fallback_to_cpu": True,
            },
            "profiling": {"enabled": False},
        }

    def tearDown(self):
        """Clean up test environment"""
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)

    def create_test_files(self, num_files=10, num_duplicates=3):
        """Create test files with known duplicates"""
        files = []

        # Create unique files
        for i in range(num_files - num_duplicates):
            file_path = self.test_dir / f"unique_{i}.txt"
            file_path.write_text(f"Unique content {i}\n" * 100)
            files.append(file_path)

        # Create duplicates
        if files:
            original = files[0]
            for i in range(num_duplicates):
                dup_path = self.test_dir / f"duplicate_{i}.txt"
                shutil.copy2(original, dup_path)
                files.append(dup_path)

        return files

    def test_basic_initialization(self):
        """Test basic finder initialization"""
        finder = IntegratedDuplicateFinder(self.config_base)
        self.assertIsNotNone(finder)
        self.assertIsNotNone(finder.hasher)

    def test_standard_mode(self):
        """Test finder in standard mode (no high-perf features)"""
        config = self.config_base.copy()
        config["hashing"]["use_high_performance"] = False

        finder = IntegratedDuplicateFinder(config)
        self.assertEqual(len(finder.stats["features_enabled"]), 0)

    @unittest.skipIf(not HIGH_PERF_AVAILABLE, "High-performance hasher not available")
    def test_high_performance_mode(self):
        """Test with high-performance hasher"""
        files = self.create_test_files(10, 3)

        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates([self.test_dir])

        # Should find 1 duplicate group (original + 3 duplicates = 4 files)
        self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

        # Check statistics
        self.assertGreater(result["stats"]["files_scanned"], 0)
        self.assertGreater(result["stats"]["scan_time"], 0)

    @unittest.skipIf(not HIGH_PERF_AVAILABLE, "High-performance hasher not available")
    def test_parallel_hashing(self):
        """Test parallel hashing feature"""
        config = self.config_base.copy()
        config["hashing"]["parallel_hashing"] = True
        config["hashing"]["num_threads"] = 2

        files = self.create_test_files(20, 5)

        finder = IntegratedDuplicateFinder(config)
        self.assertIn("parallel_hashing", finder.stats["features_enabled"])

        result = finder.find_duplicates([self.test_dir])
        self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

    @unittest.skipIf(not ADVANCED_DEDUP_AVAILABLE, "Advanced dedup not available")
    def test_bloom_filter(self):
        """Test Bloom filter pre-filtering"""
        config = self.config_base.copy()
        config["advanced_dedup"]["use_bloom_filter"] = True
        config["advanced_dedup"]["bloom_filter_size"] = 10000

        files = self.create_test_files(50, 10)

        finder = IntegratedDuplicateFinder(config)
        self.assertIn("bloom_filter", finder.stats["features_enabled"])
        self.assertIsNotNone(finder.bloom_filter)

        result = finder.find_duplicates([self.test_dir])
        self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

    @unittest.skipIf(not GPU_AVAILABLE, "GPU acceleration not available")
    def test_gpu_fallback(self):
        """Test GPU with fallback to CPU"""
        config = self.config_base.copy()
        config["gpu"]["enabled"] = True

        files = self.create_test_files(10, 3)

        finder = IntegratedDuplicateFinder(config)
        # Should either enable GPU or fall back to CPU
        result = finder.find_duplicates([self.test_dir])

        # Should still work even if GPU not available
        self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

    def test_empty_directory(self):
        """Test scanning empty directory"""
        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates([self.test_dir])

        self.assertEqual(len(result["duplicate_groups"]), 0)
        self.assertEqual(result["stats"]["files_scanned"], 0)

    def test_no_duplicates(self):
        """Test when no duplicates exist"""
        # Create only unique files
        for i in range(10):
            file_path = self.test_dir / f"unique_{i}.txt"
            file_path.write_text(f"Unique content {i}\n")

        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates([self.test_dir])

        self.assertEqual(len(result["duplicate_groups"]), 0)
        self.assertEqual(result["stats"]["files_scanned"], 10)

    def test_performance_report(self):
        """Test performance report generation"""
        files = self.create_test_files(20, 5)

        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates([self.test_dir])

        report = finder.get_performance_report()

        self.assertIn("statistics", report)
        self.assertIn("features", report)
        self.assertIn("performance", report)
        self.assertGreater(report["performance"]["files_per_second"], 0)

    def test_multiple_algorithms(self):
        """Test different hash algorithms"""
        algorithms = ["sha256", "md5"]  # xxhash/blake3 require optional deps

        for algorithm in algorithms:
            with self.subTest(algorithm=algorithm):
                config = self.config_base.copy()
                config["hashing"]["algorithm"] = algorithm
                config["hashing"]["use_high_performance"] = False  # Use standard hasher

                files = self.create_test_files(5, 2)

                finder = IntegratedDuplicateFinder(config)
                result = finder.find_duplicates([self.test_dir])

                # Should still find duplicates regardless of algorithm
                self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

                # Cleanup for next iteration
                for f in files:
                    if f.exists():
                        f.unlink()

    def test_config_from_yaml(self):
        """Test loading configuration from YAML file"""
        from integrated_finder import create_finder_from_config

        # Create test config file
        config_path = self.test_dir / "test_config.yaml"
        with open(config_path, "w") as f:
            yaml.dump(self.config_base, f)

        finder = create_finder_from_config(config_path)
        self.assertIsNotNone(finder)
        self.assertIsNotNone(finder.hasher)

    def test_large_file_count(self):
        """Test with larger file count"""
        files = self.create_test_files(100, 20)

        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates([self.test_dir])

        self.assertEqual(result["stats"]["files_scanned"], 100)
        self.assertGreaterEqual(len(result["duplicate_groups"]), 1)

    def test_exclude_patterns(self):
        """Test file exclusion patterns"""
        # Create files with different extensions
        (self.test_dir / "file1.txt").write_text("content")
        (self.test_dir / "file2.tmp").write_text("content")
        (self.test_dir / "file3.log").write_text("content")

        finder = IntegratedDuplicateFinder(self.config_base)
        result = finder.find_duplicates(
            [self.test_dir], exclude_patterns=["*.tmp", "*.log"]
        )

        # Should only scan .txt file
        self.assertEqual(result["stats"]["files_scanned"], 1)


class TestFeatureDetection(unittest.TestCase):
    """Test feature availability detection"""

    def test_module_availability(self):
        """Test that module availability is correctly detected"""
        # These should always be defined (True or False)
        self.assertIsNotNone(HIGH_PERF_AVAILABLE)
        self.assertIsNotNone(ADVANCED_DEDUP_AVAILABLE)
        self.assertIsNotNone(GPU_AVAILABLE)

        # Log what's available
        print(f"\n📊 Module Availability:")
        print(f"   High-performance: {HIGH_PERF_AVAILABLE}")
        print(f"   Advanced dedup: {ADVANCED_DEDUP_AVAILABLE}")
        print(f"   GPU acceleration: {GPU_AVAILABLE}")


if __name__ == "__main__":
    # Run tests with verbose output
    unittest.main(verbosity=2)
