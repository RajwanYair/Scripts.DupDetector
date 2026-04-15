"""
Intelligent Caching System
Multi-tier caching with smart eviction and persistent storage

Features:
- Memory cache for hot data
- Disk cache for cold data
- LRU eviction strategy
- Persistent cache across runs
- Automatic cache warming
- Cache statistics

Author: Duplicate Detector Team
Version: 3.2.0
"""

import hashlib
import json
import logging
import pickle
import sqlite3
import time
from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Set, Tuple


@dataclass
class CacheStats:
    """Cache statistics."""

    hits: int = 0
    misses: int = 0
    evictions: int = 0
    size_bytes: int = 0
    entry_count: int = 0

    @property
    def hit_rate(self) -> float:
        """Calculate hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "hits": self.hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "size_mb": self.size_bytes / (1024**2),
            "entry_count": self.entry_count,
            "hit_rate": f"{self.hit_rate * 100:.1f}%",
        }


class LRUCache:
    """In-memory LRU cache."""

    def __init__(self, max_size: int = 1000):
        """
        Initialize LRU cache.

        Args:
            max_size: Maximum number of entries
        """
        self.max_size = max_size
        self.cache = OrderedDict()
        self.stats = CacheStats()

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        if key in self.cache:
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            self.stats.hits += 1
            return self.cache[key]

        self.stats.misses += 1
        return None

    def put(self, key: str, value: Any):
        """
        Put value in cache.

        Args:
            key: Cache key
            value: Value to cache
        """
        if key in self.cache:
            # Update existing
            self.cache.move_to_end(key)
            self.cache[key] = value
        else:
            # Add new
            self.cache[key] = value

            # Evict oldest if needed
            if len(self.cache) > self.max_size:
                self.cache.popitem(last=False)
                self.stats.evictions += 1

        self.stats.entry_count = len(self.cache)

    def clear(self):
        """Clear cache."""
        self.cache.clear()
        self.stats.entry_count = 0


class PersistentCache:
    """Persistent disk-based cache using SQLite."""

    def __init__(self, cache_dir: Path, logger: Optional[logging.Logger] = None):
        """
        Initialize persistent cache.

        Args:
            cache_dir: Directory for cache files
            logger: Logger instance
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or logging.getLogger(__name__)

        self.db_path = self.cache_dir / "cache.db"
        self.stats = CacheStats()

        self._init_db()

    def _init_db(self):
        """Initialize database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                value BLOB,
                created_at REAL,
                accessed_at REAL,
                access_count INTEGER DEFAULT 0
            )
        """
        )

        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_accessed 
            ON cache(accessed_at DESC)
        """
        )

        conn.commit()
        conn.close()

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT value FROM cache WHERE key = ?
        """,
            (key,),
        )

        row = cursor.fetchone()

        if row:
            # Update access time
            cursor.execute(
                """
                UPDATE cache 
                SET accessed_at = ?, access_count = access_count + 1
                WHERE key = ?
            """,
                (time.time(), key),
            )
            conn.commit()

            self.stats.hits += 1
            value = pickle.loads(row[0])
        else:
            self.stats.misses += 1
            value = None

        conn.close()
        return value

    def put(self, key: str, value: Any):
        """
        Put value in cache.

        Args:
            key: Cache key
            value: Value to cache
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        value_bytes = pickle.dumps(value)
        now = time.time()

        cursor.execute(
            """
            INSERT OR REPLACE INTO cache 
            (key, value, created_at, accessed_at, access_count)
            VALUES (?, ?, ?, ?, COALESCE(
                (SELECT access_count FROM cache WHERE key = ?), 0
            ))
        """,
            (key, value_bytes, now, now, key),
        )

        conn.commit()
        conn.close()

        self.stats.entry_count += 1

    def clear(self):
        """Clear cache."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cache")
        conn.commit()
        conn.close()

        self.stats.entry_count = 0

    def evict_old(self, max_age_seconds: float = 86400 * 7):
        """
        Evict old entries.

        Args:
            max_age_seconds: Maximum age in seconds (default: 7 days)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff = time.time() - max_age_seconds

        cursor.execute(
            """
            DELETE FROM cache WHERE accessed_at < ?
        """,
            (cutoff,),
        )

        deleted = cursor.rowcount
        self.stats.evictions += deleted

        conn.commit()
        conn.close()

        self.logger.info(f"Evicted {deleted} old entries from persistent cache")


class IntelligentCache:
    """Two-tier intelligent cache with memory and disk storage."""

    def __init__(
        self,
        cache_dir: Path,
        memory_size: int = 1000,
        logger: Optional[logging.Logger] = None,
    ):
        """
        Initialize intelligent cache.

        Args:
            cache_dir: Directory for persistent cache
            memory_size: Maximum memory cache entries
            logger: Logger instance
        """
        self.logger = logger or logging.getLogger(__name__)

        # Two-tier cache
        self.memory_cache = LRUCache(max_size=memory_size)
        self.disk_cache = PersistentCache(cache_dir, logger)

        self.logger.info("Initialized intelligent two-tier cache")

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache (memory first, then disk).

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        # Try memory first
        value = self.memory_cache.get(key)
        if value is not None:
            return value

        # Try disk
        value = self.disk_cache.get(key)
        if value is not None:
            # Promote to memory
            self.memory_cache.put(key, value)
            return value

        return None

    def put(self, key: str, value: Any, persist: bool = True):
        """
        Put value in cache.

        Args:
            key: Cache key
            value: Value to cache
            persist: Whether to persist to disk
        """
        # Always put in memory
        self.memory_cache.put(key, value)

        # Optionally persist
        if persist:
            self.disk_cache.put(key, value)

    def clear(self, memory_only: bool = False):
        """
        Clear cache.

        Args:
            memory_only: If True, only clear memory cache
        """
        self.memory_cache.clear()

        if not memory_only:
            self.disk_cache.clear()

    def get_stats(self) -> Dict:
        """
        Get combined cache statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "memory": self.memory_cache.stats.to_dict(),
            "disk": self.disk_cache.stats.to_dict(),
        }

    def warm_up(self, keys: Set[str]):
        """
        Warm up cache by loading keys from disk to memory.

        Args:
            keys: Set of keys to warm up
        """
        loaded = 0
        for key in keys:
            value = self.disk_cache.get(key)
            if value is not None:
                self.memory_cache.put(key, value)
                loaded += 1

        self.logger.info(f"Warmed up cache: loaded {loaded}/{len(keys)} entries")


class HashCache(IntelligentCache):
    """Specialized cache for file hashes."""

    def generate_key(
        self, file_path: str, file_size: int, file_mtime: float, hash_algorithm: str
    ) -> str:
        """
        Generate cache key for file hash.

        Args:
            file_path: Path to file
            file_size: File size in bytes
            file_mtime: File modification time
            hash_algorithm: Hash algorithm name

        Returns:
            Cache key
        """
        # Key includes path, size, mtime, and algorithm
        key_data = f"{file_path}|{file_size}|{file_mtime:.0f}|{hash_algorithm}"
        return hashlib.md5(key_data.encode()).hexdigest()

    def get_hash(
        self, file_path: str, file_size: int, file_mtime: float, hash_algorithm: str
    ) -> Optional[str]:
        """
        Get cached hash.

        Args:
            file_path: Path to file
            file_size: File size in bytes
            file_mtime: File modification time
            hash_algorithm: Hash algorithm name

        Returns:
            Cached hash or None
        """
        key = self.generate_key(file_path, file_size, file_mtime, hash_algorithm)
        return self.get(key)

    def put_hash(
        self,
        file_path: str,
        file_size: int,
        file_mtime: float,
        hash_algorithm: str,
        hash_value: str,
    ):
        """
        Cache file hash.

        Args:
            file_path: Path to file
            file_size: File size in bytes
            file_mtime: File modification time
            hash_algorithm: Hash algorithm name
            hash_value: Hash value to cache
        """
        key = self.generate_key(file_path, file_size, file_mtime, hash_algorithm)
        self.put(key, hash_value, persist=True)


if __name__ == "__main__":
    import tempfile

    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Intelligent Caching System Demo")
    print("=" * 60)

    # Create cache
    with tempfile.TemporaryDirectory() as tmpdir:
        cache = IntelligentCache(Path(tmpdir), memory_size=3)

        print("\n📝 Testing cache operations...")

        # Put some values
        cache.put("key1", {"data": "value1"})
        cache.put("key2", {"data": "value2"})
        cache.put("key3", {"data": "value3"})
        cache.put("key4", {"data": "value4"})  # Should evict key1 from memory

        # Get values
        print(f"  Get key1 (should be in disk): {cache.get('key1') is not None}")
        print(f"  Get key4 (should be in memory): {cache.get('key4') is not None}")
        print(f"  Get key999 (should be None): {cache.get('key999') is None}")

        # Stats
        print("\n📊 Cache Statistics:")
        stats = cache.get_stats()
        print(f"  Memory: {stats['memory']}")
        print(f"  Disk: {stats['disk']}")

        # Hash cache
        print("\n🔐 Testing hash cache...")
        hash_cache = HashCache(Path(tmpdir) / "hashes", memory_size=100)

        hash_cache.put_hash("/path/to/file.txt", 1024, time.time(), "xxhash", "abc123")
        cached = hash_cache.get_hash("/path/to/file.txt", 1024, time.time(), "xxhash")
        print(f"  Cached hash: {cached}")

    print("\n✨ Features:")
    print("  • Two-tier caching (memory + disk)")
    print("  • LRU eviction strategy")
    print("  • Persistent cache across runs")
    print("  • Cache warming")
    print("  • Hit rate statistics")
    print("  • Specialized hash caching")

    print("=" * 60)
