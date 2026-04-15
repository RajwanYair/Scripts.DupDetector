"""
Enhanced Core Processing Components

Contains the core logic for file processing, hashing, caching, and duplicate detection.

Performance Enhancements (Sprint 1):
- High-performance hash algorithms (xxHash, BLAKE3)
- Adaptive algorithm selection
- Memory-mapped I/O for large files
- Parallel processing optimization
"""

import csv
import hashlib
import json
import logging
import mmap
import os
import sqlite3
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import psutil

from temp_utils import TempDirManager, get_cache_dir

# Import high-performance hasher
try:
    from high_performance_hash import (
        BLAKE3_AVAILABLE,
        XXHASH_AVAILABLE,
        HighPerformanceHasher,
        fast_hash_file,
    )

    HIGH_PERF_AVAILABLE = True
except ImportError:
    HIGH_PERF_AVAILABLE = False
    logging.warning("High-performance hasher not available. Using standard algorithms.")


class CacheManager:
    """Manages persistent caching of file metadata and hashes"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.enabled = config.get("enabled", True)

        # Get cache location with cross-platform support
        cache_location = config.get("location")
        if cache_location:
            cache_dir = Path(cache_location)
        else:
            cache_dir = get_cache_dir()

        # Ensure cache directory exists
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
        except (PermissionError, OSError) as e:
            self.logger.warning(
                f"Cannot create cache directory {cache_dir}, using temp: {e}"
            )
            cache_dir = get_cache_dir()  # This will fallback to temp

        self.db_path = cache_dir / config.get("database_file", "dup_cache.db")
        self.max_age_days = config.get("max_age_days", 30)
        self.connection = None
        self.logger = logging.getLogger(__name__)

        if self.enabled:
            self._initialize_database()

    def _initialize_database(self):
        """Initialize the SQLite cache database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS file_cache (
                    path TEXT PRIMARY KEY,
                    size INTEGER,
                    mtime REAL,
                    fingerprint INTEGER,
                    hash_value TEXT,
                    algorithm TEXT,
                    cached_at REAL,
                    access_count INTEGER DEFAULT 1
                )
            """
            )

            self.connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_size_mtime 
                ON file_cache(size, mtime)
            """
            )

            self.connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_hash_algorithm 
                ON file_cache(hash_value, algorithm)
            """
            )

            self.connection.commit()

            # Vacuum if configured
            if self.config.get("vacuum_on_startup", False):
                self._vacuum_database()

            # Clean old entries
            self._cleanup_old_entries()

            self.logger.debug(f"Cache database initialized: {self.db_path}")

        except Exception as e:
            self.logger.error(f"Failed to initialize cache database: {e}")
            self.enabled = False

    def _vacuum_database(self):
        """Vacuum the database to reclaim space"""
        try:
            self.connection.execute("VACUUM")
            self.logger.debug("Database vacuumed")
        except Exception as e:
            self.logger.warning(f"Failed to vacuum database: {e}")

    def _cleanup_old_entries(self):
        """Remove cache entries older than max_age_days"""
        if self.max_age_days <= 0:
            return

        try:
            cutoff_time = time.time() - (self.max_age_days * 24 * 3600)
            cursor = self.connection.execute(
                "DELETE FROM file_cache WHERE cached_at < ?", (cutoff_time,)
            )
            deleted_count = cursor.rowcount
            self.connection.commit()

            if deleted_count > 0:
                self.logger.debug(f"Cleaned up {deleted_count} old cache entries")

        except Exception as e:
            self.logger.warning(f"Failed to cleanup old cache entries: {e}")

    def get_cached_result(
        self, file_path: str, size: int, mtime: float
    ) -> Optional[Tuple[int, str, str]]:
        """Get cached fingerprint and hash for a file"""
        if not self.enabled or not self.connection:
            return None

        try:
            cursor = self.connection.execute(
                "SELECT fingerprint, hash_value, algorithm FROM file_cache "
                "WHERE path = ? AND size = ? AND mtime = ?",
                (file_path, size, mtime),
            )

            result = cursor.fetchone()
            if result:
                # Update access count
                self.connection.execute(
                    "UPDATE file_cache SET access_count = access_count + 1 "
                    "WHERE path = ?",
                    (file_path,),
                )
                self.connection.commit()

                return result

        except Exception as e:
            self.logger.debug(f"Error querying cache for {file_path}: {e}")

        return None

    def cache_result(
        self,
        file_path: str,
        size: int,
        mtime: float,
        fingerprint: int,
        hash_value: str,
        algorithm: str,
    ):
        """Cache the fingerprint and hash for a file"""
        if not self.enabled or not self.connection:
            return

        try:
            current_time = time.time()
            self.connection.execute(
                "INSERT OR REPLACE INTO file_cache "
                "(path, size, mtime, fingerprint, hash_value, algorithm, cached_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    file_path,
                    size,
                    mtime,
                    fingerprint,
                    hash_value,
                    algorithm,
                    current_time,
                ),
            )
            self.connection.commit()

        except Exception as e:
            self.logger.debug(f"Error caching result for {file_path}: {e}")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        if not self.enabled or not self.connection:
            return {"enabled": False}

        try:
            cursor = self.connection.execute("SELECT COUNT(*) FROM file_cache")
            total_entries = cursor.fetchone()[0]

            cursor = self.connection.execute(
                "SELECT COUNT(*) FROM file_cache WHERE cached_at > ?",
                (time.time() - 24 * 3600,),  # Last 24 hours
            )
            recent_entries = cursor.fetchone()[0]

            return {
                "enabled": True,
                "database_file": self.db_path,
                "total_entries": total_entries,
                "recent_entries": recent_entries,
                "max_age_days": self.max_age_days,
            }

        except Exception as e:
            self.logger.error(f"Error getting cache stats: {e}")
            return {"enabled": True, "error": str(e)}

    def close(self):
        """Close the database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None


class HashManager:
    """Manages different hashing algorithms and methods with high-performance support"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.algorithm = config.get("algorithm", "auto")  # Changed default to 'auto'
        self.logger = logging.getLogger(__name__)

        # Use high-performance hasher if available
        if HIGH_PERF_AVAILABLE:
            self.use_high_perf = True
            cryptographic = config.get("cryptographic", False)
            self.hp_hasher = HighPerformanceHasher(
                algorithm=self.algorithm, cryptographic=cryptographic
            )
            self.logger.info(
                f"Using high-performance hasher with algorithm: {self.algorithm}"
            )
            if XXHASH_AVAILABLE:
                self.logger.info("  ✓ xxHash3 available (50-100x faster than MD5)")
            if BLAKE3_AVAILABLE:
                self.logger.info("  ✓ BLAKE3 available (multithreaded cryptographic)")
        else:
            self.use_high_perf = False
            self.hasher = self._get_hasher()
            self.logger.info(f"Using standard hasher: {self.hasher.name}")
            self.logger.warning(
                "Consider installing high-performance hashers: pip install xxhash blake3"
            )

    def _get_hasher(self):
        """Get the best available hasher (legacy fallback)"""
        algorithm = self.algorithm.lower()

        if algorithm == "auto" or algorithm == "blake3":
            try:
                import blake3

                return Blake3Hasher()
            except ImportError:
                self.logger.warning("blake3 not available, falling back to SHA-256")
                return SHA256Hasher()
        elif algorithm == "sha256":
            return SHA256Hasher()
        elif algorithm == "sha1":
            return SHA1Hasher()
        elif algorithm == "md5":
            return MD5Hasher()
        else:
            self.logger.warning(f"Unknown algorithm {algorithm}, using SHA-256")
            return SHA256Hasher()

    def hash_data(self, data: bytes) -> str:
        """Hash the given data"""
        if self.use_high_perf:
            return self.hp_hasher.hash_data(data)
        return self.hasher.hash(data)

    def hash_file(self, file_path: Union[str, Path], block_size: int = 65536) -> str:
        """Hash a file efficiently"""
        path = Path(file_path)

        try:
            if self.use_high_perf:
                # Use high-performance hasher
                result = self.hp_hasher.hash_file(path)
                return result["hash"]
            else:
                # Legacy method
                # Use memory mapping for large files
                if path.stat().st_size > 10 * 1024 * 1024:  # > 10MB
                    return self._hash_file_mmap(path)
                else:
                    return self._hash_file_blocks(path, block_size)

        except Exception as e:
            self.logger.error(f"Error hashing file {path}: {e}")
            raise

    def hash_file_with_stats(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Hash a file and return statistics (only available with high-perf hasher)

        Returns:
            Dict with 'hash', 'algorithm', 'size', 'time_ms', 'throughput_mb_s'
        """
        if self.use_high_perf:
            return self.hp_hasher.hash_file(file_path)
        else:
            # Fallback for legacy hasher
            path = Path(file_path)
            hash_value = self.hash_file(path)
            return {
                "hash": hash_value,
                "algorithm": self.hasher.name if hasattr(self, "hasher") else "unknown",
                "size": path.stat().st_size,
                "time_ms": 0,
                "throughput_mb_s": 0,
            }

    def _hash_file_mmap(self, file_path: Path) -> str:
        """Hash a file using memory mapping"""
        with open(file_path, "rb") as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                return self.hasher.hash(mm)

    def _hash_file_blocks(self, file_path: Path, block_size: int) -> str:
        """Hash a file by reading in blocks"""
        hasher_obj = self.hasher.create()

        with open(file_path, "rb") as f:
            while True:
                block = f.read(block_size)
                if not block:
                    break
                hasher_obj.update(block)

        return hasher_obj.hexdigest()

    def fingerprint_data(self, data: bytes) -> int:
        """Generate a fast fingerprint for data"""
        return sum(data) & 0xFFFFFFFFFFFFFFFF


class BaseHasher:
    """Base class for hash algorithms"""

    name = "base"

    def hash(self, data: bytes) -> str:
        """Hash data and return hex digest"""
        raise NotImplementedError

    def create(self):
        """Create a new hasher object for incremental hashing"""
        raise NotImplementedError


class Blake3Hasher(BaseHasher):
    name = "blake3"

    def hash(self, data: bytes) -> str:
        import blake3

        return blake3.blake3(data).hexdigest()

    def create(self):
        import blake3

        return blake3.blake3()


class SHA256Hasher(BaseHasher):
    name = "sha256"

    def hash(self, data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def create(self):
        return hashlib.sha256()


class SHA1Hasher(BaseHasher):
    name = "sha1"

    def hash(self, data: bytes) -> str:
        return hashlib.sha1(data).hexdigest()

    def create(self):
        return hashlib.sha1()


class MD5Hasher(BaseHasher):
    name = "md5"

    def hash(self, data: bytes) -> str:
        return hashlib.md5(data).hexdigest()

    def create(self):
        return hashlib.md5()


class FileProcessor:
    """Handles file I/O and processing"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.block_size = config.get("block_size", 65536)
        self.mmap_threshold = config.get("mmap_threshold", 10 * 1024 * 1024)
        self.max_workers = config.get("max_workers") or (os.cpu_count() - 1)
        self.chunk_size = config.get("chunk_size", 1000)
        self.logger = logging.getLogger(__name__)

    def read_file_data(self, file_path: Union[str, Path]) -> bytes:
        """Read file data efficiently"""
        path = Path(file_path)
        size = path.stat().st_size

        if size > self.mmap_threshold:
            return self._read_file_mmap(path)
        else:
            return self._read_file_blocks(path)

    def _read_file_mmap(self, file_path: Path) -> bytes:
        """Read file using memory mapping"""
        with open(file_path, "rb") as f:
            with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                return bytes(mm)

    def _read_file_blocks(self, file_path: Path) -> bytes:
        """Read file in blocks"""
        data = bytearray()
        with open(file_path, "rb") as f:
            while True:
                block = f.read(self.block_size)
                if not block:
                    break
                data.extend(block)
        return bytes(data)

    def get_file_metadata(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Get file metadata"""
        path = Path(file_path)
        stat = path.stat()

        return {
            "path": str(path),
            "size": stat.st_size,
            "mtime": stat.st_mtime,
            "ctime": stat.st_ctime,
            "is_symlink": path.is_symlink(),
            "extension": path.suffix.lower(),
        }


class DuplicateFinderCore:
    """Core duplicate finding logic"""

    def __init__(
        self,
        config: Dict[str, Any],
        cache_manager: CacheManager,
        hash_manager: HashManager,
        file_processor: FileProcessor,
        logger: logging.Logger,
    ):
        self.config = config
        self.cache_manager = cache_manager
        self.hash_manager = hash_manager
        self.file_processor = file_processor
        self.logger = logger

        # Performance monitoring
        self.memory_limit = (
            config.get("advanced", {}).get("memory_limit_mb", 1024) * 1024 * 1024
        )

    def process_file(
        self, file_entry: Tuple[str, Union[str, Path]]
    ) -> Optional[Dict[str, Any]]:
        """Process a single file and return its metadata and hash"""
        source, file_path = file_entry

        try:
            # Check memory usage
            if self._check_memory_usage():
                self.logger.warning("Memory usage high, skipping file processing")
                return None

            if source == "local":
                return self._process_local_file(file_path)
            elif source == "s3":
                return self._process_s3_file(file_path)
            elif source == "azure":
                return self._process_azure_file(file_path)
            elif source == "gcs":
                return self._process_gcs_file(file_path)
            else:
                self.logger.warning(f"Unknown source type: {source}")
                return None

        except Exception as e:
            self.logger.debug(f"Error processing {file_path}: {e}")
            return None

    def _check_memory_usage(self) -> bool:
        """Check if memory usage exceeds limits"""
        try:
            process = psutil.Process()
            memory_usage = process.memory_info().rss
            return memory_usage > self.memory_limit
        except Exception:
            return False

    def _process_local_file(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Process a local file"""
        path = Path(file_path)
        metadata = self.file_processor.get_file_metadata(path)

        # Check cache first
        cached_result = self.cache_manager.get_cached_result(
            str(path), metadata["size"], metadata["mtime"]
        )

        if cached_result:
            fingerprint, hash_value, algorithm = cached_result
            metadata.update(
                {
                    "fingerprint": fingerprint,
                    "hash": hash_value,
                    "algorithm": algorithm,
                    "cached": True,
                }
            )
        else:
            # Read and process file
            data = self.file_processor.read_file_data(path)
            fingerprint = self.hash_manager.fingerprint_data(data)
            hash_value = self.hash_manager.hash_data(data)

            metadata.update(
                {
                    "fingerprint": fingerprint,
                    "hash": hash_value,
                    "algorithm": self.hash_manager.hasher.name,
                    "cached": False,
                }
            )

            # Cache the result
            self.cache_manager.cache_result(
                str(path),
                metadata["size"],
                metadata["mtime"],
                fingerprint,
                hash_value,
                self.hash_manager.hasher.name,
            )

        # Add perceptual hashes if enabled
        if self.config.get("hashing", {}).get("use_perceptual", False):
            metadata.update(self._get_perceptual_hashes(path))

        return metadata

    def _process_s3_file(self, file_path: str) -> Dict[str, Any]:
        """Process an S3 file"""
        # Implementation for S3 file processing
        # This would download the file temporarily and process it
        self.logger.debug(f"Processing S3 file: {file_path}")
        # Placeholder implementation
        return None

    def _process_azure_file(self, file_path: str) -> Dict[str, Any]:
        """Process an Azure Blob file"""
        # Implementation for Azure file processing
        self.logger.debug(f"Processing Azure file: {file_path}")
        # Placeholder implementation
        return None

    def _process_gcs_file(self, file_path: str) -> Dict[str, Any]:
        """Process a Google Cloud Storage file"""
        # Implementation for GCS file processing
        self.logger.debug(f"Processing GCS file: {file_path}")
        # Placeholder implementation
        return None

    def _get_perceptual_hashes(self, file_path: Path) -> Dict[str, Any]:
        """Get perceptual hashes for images and audio files"""
        result = {}

        try:
            # Image hash
            if file_path.suffix.lower() in [".jpg", ".jpeg", ".png", ".gif", ".bmp"]:
                result["image_hash"] = self._get_image_hash(file_path)

            # Audio fingerprint
            if file_path.suffix.lower() in [".mp3", ".wav", ".flac", ".ogg", ".m4a"]:
                result["audio_hash"] = self._get_audio_hash(file_path)

        except Exception as e:
            self.logger.debug(f"Error getting perceptual hashes for {file_path}: {e}")

        return result

    def _get_image_hash(self, file_path: Path) -> Optional[str]:
        """Get perceptual hash for an image"""
        try:
            import imagehash
            from PIL import Image

            with Image.open(file_path) as img:
                return str(imagehash.phash(img))

        except ImportError:
            self.logger.debug("PIL or imagehash not available for image hashing")
            return None
        except Exception as e:
            self.logger.debug(f"Error hashing image {file_path}: {e}")
            return None

    def _get_audio_hash(self, file_path: Path) -> Optional[str]:
        """Get audio fingerprint"""
        try:
            import acoustid

            duration, fingerprint = acoustid.fingerprint_file(str(file_path))
            return fingerprint

        except ImportError:
            self.logger.debug("acoustid not available for audio fingerprinting")
            return None
        except Exception as e:
            self.logger.debug(f"Error fingerprinting audio {file_path}: {e}")
            return None

    def find_exact_duplicates(
        self, file_results: List[Dict[str, Any]]
    ) -> List[List[Dict[str, Any]]]:
        """Find exact duplicates based on hash values"""
        hash_groups = defaultdict(list)

        for file_result in file_results:
            hash_value = file_result.get("hash")
            if hash_value:
                hash_groups[hash_value].append(file_result)

        # Return only groups with more than one file
        return [group for group in hash_groups.values() if len(group) > 1]

    def find_perceptual_duplicates(
        self, file_results: List[Dict[str, Any]]
    ) -> List[List[Dict[str, Any]]]:
        """Find perceptual duplicates for images and audio"""
        perceptual_groups = defaultdict(list)

        for file_result in file_results:
            # Group by image hash
            image_hash = file_result.get("image_hash")
            if image_hash:
                perceptual_groups[("image", image_hash)].append(file_result)

            # Group by audio hash
            audio_hash = file_result.get("audio_hash")
            if audio_hash:
                perceptual_groups[("audio", audio_hash)].append(file_result)

        return [group for group in perceptual_groups.values() if len(group) > 1]

    def find_fuzzy_duplicates(
        self, file_results: List[Dict[str, Any]]
    ) -> List[List[Dict[str, Any]]]:
        """Find fuzzy duplicates based on content similarity"""
        if not self.config.get("hashing", {}).get("use_fuzzy", False):
            return []

        try:
            import Levenshtein
        except ImportError:
            self.logger.warning("python-Levenshtein not available for fuzzy matching")
            return []

        threshold = self.config.get("hashing", {}).get("fuzzy_threshold", 0.85)
        fuzzy_groups = []
        processed = set()

        for i, file1 in enumerate(file_results):
            if file1["path"] in processed:
                continue

            group = [file1]
            processed.add(file1["path"])

            for j, file2 in enumerate(file_results[i + 1 :], i + 1):
                if file2["path"] in processed:
                    continue

                similarity = self._calculate_file_similarity(file1, file2)
                if similarity >= threshold:
                    group.append(file2)
                    processed.add(file2["path"])

            if len(group) > 1:
                fuzzy_groups.append(group)

        return fuzzy_groups

    def _calculate_file_similarity(
        self, file1: Dict[str, Any], file2: Dict[str, Any]
    ) -> float:
        """Calculate similarity between two files"""
        try:
            import Levenshtein

            # Read first 64KB of each file for comparison
            path1 = Path(file1["path"])
            path2 = Path(file2["path"])

            with open(path1, "rb") as f1, open(path2, "rb") as f2:
                data1 = f1.read(65536)
                data2 = f2.read(65536)

            return Levenshtein.ratio(data1, data2)

        except Exception as e:
            self.logger.debug(f"Error calculating similarity: {e}")
            return 0.0


class ReportGenerator:
    """Generates various output reports"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.reports_config = config.get("reports", {})
        self.logger = logging.getLogger(__name__)

    def generate_reports(
        self, duplicate_groups: Dict[str, List[List[Dict]]], stats: Any
    ) -> Dict[str, str]:
        """Generate all configured report formats"""
        report_paths = {}

        # JSON report
        json_file = self.reports_config.get("json_file")
        if json_file:
            report_paths["json"] = self._generate_json_report(
                duplicate_groups, stats, json_file
            )

        # CSV report
        csv_file = self.reports_config.get("csv_file")
        if csv_file:
            report_paths["csv"] = self._generate_csv_report(duplicate_groups, csv_file)

        # HTML report
        html_file = self.reports_config.get("html_file")
        if html_file:
            report_paths["html"] = self._generate_html_report(
                duplicate_groups, stats, html_file
            )

        return report_paths

    def _generate_json_report(
        self, duplicate_groups: Dict[str, List[List[Dict]]], stats: Any, filename: str
    ) -> str:
        """Generate JSON report"""
        report_data = {
            "timestamp": datetime.now().isoformat(),
            "statistics": {
                "files_scanned": stats.files_scanned,
                "files_processed": stats.files_processed,
                "files_skipped": stats.files_skipped,
                "files_errored": stats.files_errored,
                "duplicate_groups": stats.duplicate_groups,
                "total_duplicates": stats.total_duplicates,
                "bytes_processed": stats.bytes_processed,
            },
            "duplicate_groups": duplicate_groups,
        }

        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2, default=str)

        self.logger.info(f"Generated JSON report: {path}")
        return str(path)

    def _generate_csv_report(
        self, duplicate_groups: Dict[str, List[List[Dict]]], filename: str
    ) -> str:
        """Generate CSV report"""
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["group_type", "group_id", "file_path", "size_bytes", "hash"]
            )

            for group_type, groups in duplicate_groups.items():
                for group_id, group in enumerate(groups, 1):
                    for file_info in group:
                        writer.writerow(
                            [
                                group_type,
                                group_id,
                                file_info.get("path", ""),
                                file_info.get("size", 0),
                                file_info.get("hash", ""),
                            ]
                        )

        self.logger.info(f"Generated CSV report: {path}")
        return str(path)

    def _generate_html_report(
        self, duplicate_groups: Dict[str, List[List[Dict]]], stats: Any, filename: str
    ) -> str:
        """Generate HTML report"""
        path = Path(filename)
        path.parent.mkdir(parents=True, exist_ok=True)

        html_content = self._create_html_content(duplicate_groups, stats)

        with open(path, "w", encoding="utf-8") as f:
            f.write(html_content)

        self.logger.info(f"Generated HTML report: {path}")
        return str(path)

    def _create_html_content(
        self, duplicate_groups: Dict[str, List[List[Dict]]], stats: Any
    ) -> str:
        """Create HTML content for the report"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Duplicate Files Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .stats {{ background: #f0f0f0; padding: 10px; border-radius: 5px; margin-bottom: 20px; }}
        .group {{ margin-bottom: 20px; border: 1px solid #ddd; padding: 10px; border-radius: 5px; }}
        .group-header {{ font-weight: bold; background: #e0e0e0; padding: 5px; margin: -10px -10px 10px -10px; }}
        .file {{ margin: 5px 0; padding: 5px; background: #f9f9f9; }}
        .file-path {{ font-family: monospace; }}
        .file-size {{ color: #666; }}
    </style>
</head>
<body>
    <h1>Duplicate Files Report</h1>
    <div class="stats">
        <h2>Statistics</h2>
        <p>Files Scanned: {stats.files_scanned}</p>
        <p>Files Processed: {stats.files_processed}</p>
        <p>Files Skipped: {stats.files_skipped}</p>
        <p>Files with Errors: {stats.files_errored}</p>
        <p>Duplicate Groups: {stats.duplicate_groups}</p>
        <p>Total Duplicates: {stats.total_duplicates}</p>
        <p>Bytes Processed: {stats.bytes_processed:,}</p>
        <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
"""

        for group_type, groups in duplicate_groups.items():
            html += f"<h2>{group_type.title()} Duplicates ({len(groups)} groups)</h2>\n"

            for i, group in enumerate(groups, 1):
                html += f'<div class="group">\n'
                html += (
                    f'<div class="group-header">Group {i} ({len(group)} files)</div>\n'
                )

                for file_info in group:
                    size_mb = file_info.get("size", 0) / (1024 * 1024)
                    html += f'<div class="file">\n'
                    html += (
                        f'<div class="file-path">{file_info.get("path", "")}</div>\n'
                    )
                    html += f'<div class="file-size">Size: {size_mb:.2f} MB</div>\n'
                    html += f"</div>\n"

                html += f"</div>\n"

        html += """
</body>
</html>
"""
        return html


class NotificationManager:
    """Manages email and webhook notifications"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)

    def send_notifications(
        self,
        duplicate_groups: Dict[str, List[List[Dict]]],
        stats: Any,
        report_paths: Dict[str, str],
    ):
        """Send all configured notifications"""
        # Email notification
        email_config = self.config.get("email", {})
        if email_config.get("enabled", False):
            self._send_email_notification(
                duplicate_groups, stats, report_paths, email_config
            )

        # Webhook notification
        webhook_config = self.config.get("webhook", {})
        if webhook_config.get("enabled", False):
            self._send_webhook_notification(duplicate_groups, stats, webhook_config)

    def _send_email_notification(
        self, duplicate_groups: Dict, stats: Any, report_paths: Dict, config: Dict
    ):
        """Send email notification"""
        try:
            import smtplib
            from email.mime.multipart import MIMEMultipart
            from email.mime.text import MIMEText

            # Create email content
            subject = (
                f"{config.get('subject_prefix', '[DupFinder]')} Duplicate scan complete"
            )

            body = f"""
Duplicate file scan completed successfully.

Statistics:
- Files Scanned: {stats.files_scanned}
- Files Processed: {stats.files_processed}
- Duplicate Groups: {stats.duplicate_groups}
- Total Duplicates: {stats.total_duplicates}

Reports generated:
{chr(10).join(f"- {type_}: {path}" for type_, path in report_paths.items())}

Summary by type:
{chr(10).join(f"- {type_}: {len(groups)} groups" for type_, groups in duplicate_groups.items())}
"""

            msg = MIMEMultipart()
            msg["From"] = config.get("from_address", "dupfinder@localhost")
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            # Send to all recipients
            to_addresses = config.get("to_addresses", [])
            if to_addresses:
                # Connect to SMTP server
                server = smtplib.SMTP(
                    config["smtp_server"], config.get("smtp_port", 587)
                )

                if config.get("use_tls", True):
                    server.starttls()

                username = config.get("username") or os.environ.get("SMTP_USERNAME")
                password = config.get("password") or os.environ.get("SMTP_PASSWORD")

                if username and password:
                    server.login(username, password)

                for to_addr in to_addresses:
                    msg["To"] = to_addr
                    server.send_message(msg)
                    del msg["To"]

                server.quit()
                self.logger.info(
                    f"Email notification sent to {len(to_addresses)} recipients"
                )

        except Exception as e:
            self.logger.error(f"Failed to send email notification: {e}")

    def _send_webhook_notification(
        self, duplicate_groups: Dict, stats: Any, config: Dict
    ):
        """Send webhook notification"""
        try:
            import requests

            webhook_url = config.get("url") or os.environ.get("WEBHOOK_URL")
            if not webhook_url:
                self.logger.warning("No webhook URL configured")
                return

            payload = {
                "timestamp": datetime.now().isoformat(),
                "statistics": {
                    "files_scanned": stats.files_scanned,
                    "files_processed": stats.files_processed,
                    "duplicate_groups": stats.duplicate_groups,
                    "total_duplicates": stats.total_duplicates,
                },
                "summary": {
                    group_type: len(groups)
                    for group_type, groups in duplicate_groups.items()
                },
            }

            timeout = config.get("timeout", 30)
            retry_count = config.get("retry_count", 3)

            for attempt in range(retry_count):
                try:
                    response = requests.post(webhook_url, json=payload, timeout=timeout)
                    response.raise_for_status()
                    self.logger.info("Webhook notification sent successfully")
                    break
                except requests.exceptions.RequestException as e:
                    if attempt < retry_count - 1:
                        self.logger.warning(
                            f"Webhook attempt {attempt + 1} failed, retrying: {e}"
                        )
                        time.sleep(2**attempt)  # Exponential backoff
                    else:
                        raise

        except Exception as e:
            self.logger.error(f"Failed to send webhook notification: {e}")
