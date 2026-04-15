"""
Advanced Deduplication Algorithms

Implements state-of-the-art deduplication techniques:
- Content-Defined Chunking (CDC) for partial duplicate detection
- Bloom filters for fast pre-filtering
- Locality-Sensitive Hashing (LSH) for near-duplicates
- Rolling hash for incremental scanning

Part of Sprint 1 Phase 2: Advanced Deduplication
"""

import hashlib
import logging
import struct
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

import mmh3  # MurmurHash3 for Bloom filter

# Try to import high-performance hasher
try:
    from high_performance_hash import fast_hash_data

    FAST_HASH_AVAILABLE = True
except ImportError:
    FAST_HASH_AVAILABLE = False

    def fast_hash_data(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()


class ContentDefinedChunker:
    """
    Content-Defined Chunking (CDC) for partial duplicate detection

    Uses rolling hash to split files into variable-size chunks at content-based
    boundaries. This allows detecting partial duplicates even when files have
    insertions, deletions, or modifications.

    Algorithm: FastCDC (2016) - Fast Content-Defined Chunking
    Paper: https://www.usenix.org/conference/atc16/technical-sessions/presentation/xia
    """

    # Constants for FastCDC
    GEAR_TABLE = None  # Initialized on first use

    def __init__(
        self,
        min_chunk_size: int = 4 * 1024,  # 4KB
        avg_chunk_size: int = 16 * 1024,  # 16KB
        max_chunk_size: int = 64 * 1024,  # 64KB
        normalize: bool = True,
    ):
        """
        Initialize CDC chunker

        Args:
            min_chunk_size: Minimum chunk size in bytes
            avg_chunk_size: Average target chunk size (used for mask calculation)
            max_chunk_size: Maximum chunk size in bytes
            normalize: Use normalized chunking for better dedup ratio
        """
        self.min_chunk_size = min_chunk_size
        self.avg_chunk_size = avg_chunk_size
        self.max_chunk_size = max_chunk_size
        self.normalize = normalize

        # Calculate mask for chunk boundary detection
        # Mask determines average chunk size: avg_size ≈ 2^(bits_in_mask + 1)
        self.mask = (1 << self._calculate_mask_bits()) - 1

        # Initialize gear table for rolling hash
        if ContentDefinedChunker.GEAR_TABLE is None:
            ContentDefinedChunker.GEAR_TABLE = self._generate_gear_table()

        self.logger = logging.getLogger(__name__)
        self.logger.debug(
            f"CDC initialized: min={min_chunk_size}, avg={avg_chunk_size}, max={max_chunk_size}"
        )

    def _calculate_mask_bits(self) -> int:
        """Calculate number of bits in mask based on average chunk size"""
        import math

        # avg_chunk_size ≈ 2^(bits + 1)
        bits = int(math.log2(self.avg_chunk_size)) - 1
        return max(8, min(bits, 20))  # Clamp between 8 and 20 bits

    def _generate_gear_table(self) -> List[int]:
        """Generate gear table for fast rolling hash"""
        import random

        random.seed(0x12345678)  # Fixed seed for reproducibility
        return [random.getrandbits(64) for _ in range(256)]

    def chunk_data(self, data: bytes) -> List[Tuple[int, int, str]]:
        """
        Chunk data using content-defined chunking

        Args:
            data: Data to chunk

        Returns:
            List of (offset, length, hash) tuples for each chunk
        """
        chunks = []
        data_len = len(data)

        if data_len == 0:
            return chunks

        offset = 0

        while offset < data_len:
            # Find next chunk boundary
            chunk_end = self._find_chunk_boundary(data, offset, data_len)
            chunk_data = data[offset:chunk_end]

            # Hash the chunk
            if FAST_HASH_AVAILABLE:
                chunk_hash = fast_hash_data(chunk_data)
            else:
                chunk_hash = hashlib.sha256(chunk_data).hexdigest()

            chunks.append((offset, len(chunk_data), chunk_hash))
            offset = chunk_end

        return chunks

    def _find_chunk_boundary(self, data: bytes, start: int, data_len: int) -> int:
        """
        Find next chunk boundary using rolling hash

        Returns:
            Offset of chunk boundary
        """
        # Enforce minimum chunk size
        offset = min(start + self.min_chunk_size, data_len)

        if offset >= data_len:
            return data_len

        # Enforce maximum chunk size
        max_offset = min(start + self.max_chunk_size, data_len)

        # Rolling hash to find boundary
        hash_value = 0
        gear = self.GEAR_TABLE

        # Use normalized chunking if enabled
        if self.normalize:
            # Normalized chunking: check mask at normalized positions
            normalized_bits = 2
            normalized_mask = self.mask >> normalized_bits

            for i in range(offset, max_offset):
                byte = data[i]
                hash_value = ((hash_value << 1) + gear[byte]) & 0xFFFFFFFFFFFFFFFF

                # Check for boundary
                if (hash_value & normalized_mask) == 0:
                    return i + 1
        else:
            # Standard chunking
            for i in range(offset, max_offset):
                byte = data[i]
                hash_value = ((hash_value << 1) + gear[byte]) & 0xFFFFFFFFFFFFFFFF

                # Check for boundary
                if (hash_value & self.mask) == 0:
                    return i + 1

        # Reached max size
        return max_offset

    def chunk_file(self, file_path: Path) -> List[Tuple[int, int, str]]:
        """
        Chunk a file using CDC

        Args:
            file_path: Path to file

        Returns:
            List of (offset, length, hash) tuples for each chunk
        """
        with open(file_path, "rb") as f:
            data = f.read()

        return self.chunk_data(data)

    def find_common_chunks(
        self, chunks1: List[Tuple[int, int, str]], chunks2: List[Tuple[int, int, str]]
    ) -> Tuple[int, int, float]:
        """
        Find common chunks between two files

        Args:
            chunks1: Chunks from first file
            chunks2: Chunks from second file

        Returns:
            (common_bytes, total_bytes, similarity_ratio)
        """
        # Build hash set for chunks1
        chunk_hashes1 = {hash: size for _, size, hash in chunks1}

        # Count common bytes
        common_bytes = 0
        for _, size, hash in chunks2:
            if hash in chunk_hashes1:
                common_bytes += min(size, chunk_hashes1[hash])

        # Calculate total bytes
        total_bytes1 = sum(size for _, size, _ in chunks1)
        total_bytes2 = sum(size for _, size, _ in chunks2)
        total_bytes = max(total_bytes1, total_bytes2)

        if total_bytes == 0:
            return 0, 0, 0.0

        similarity = common_bytes / total_bytes

        return common_bytes, total_bytes, similarity


class BloomFilter:
    """
    Bloom filter for fast duplicate pre-filtering

    A space-efficient probabilistic data structure for membership testing.
    False positives are possible, but false negatives are not.

    Use this to quickly eliminate files that are definitely not duplicates
    before performing expensive full hashing.
    """

    def __init__(
        self, expected_items: int = 1000000, false_positive_rate: float = 0.01
    ):
        """
        Initialize Bloom filter

        Args:
            expected_items: Expected number of items to store
            false_positive_rate: Desired false positive rate (0.01 = 1%)
        """
        import math

        # Calculate optimal size and number of hash functions
        # m = -(n * ln(p)) / (ln(2)^2)
        # k = (m/n) * ln(2)

        self.expected_items = expected_items
        self.false_positive_rate = false_positive_rate

        # Size in bits
        self.size = int(
            -(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)
        )

        # Number of hash functions
        self.hash_count = int((self.size / expected_items) * math.log(2))
        self.hash_count = max(1, min(self.hash_count, 20))  # Clamp between 1 and 20

        # Bit array (use bytearray for memory efficiency)
        self.bit_array = bytearray((self.size + 7) // 8)

        self.items_added = 0

        self.logger = logging.getLogger(__name__)
        self.logger.debug(
            f"Bloom filter initialized: size={self.size} bits "
            f"({self.size / 8 / 1024 / 1024:.2f} MB), "
            f"hash_count={self.hash_count}, "
            f"expected_items={expected_items}"
        )

    def _get_bit_positions(self, item: str) -> List[int]:
        """Get bit positions for an item using multiple hash functions"""
        positions = []

        # Use MurmurHash3 with different seeds
        for i in range(self.hash_count):
            hash_value = mmh3.hash(item, seed=i) % self.size
            positions.append(hash_value)

        return positions

    def add(self, item: str):
        """Add an item to the Bloom filter"""
        for pos in self._get_bit_positions(item):
            byte_index = pos // 8
            bit_index = pos % 8
            self.bit_array[byte_index] |= 1 << bit_index

        self.items_added += 1

    def contains(self, item: str) -> bool:
        """
        Check if item might be in the filter

        Returns:
            True: Item might be present (could be false positive)
            False: Item is definitely not present
        """
        for pos in self._get_bit_positions(item):
            byte_index = pos // 8
            bit_index = pos % 8
            if not (self.bit_array[byte_index] & (1 << bit_index)):
                return False  # Definitely not present

        return True  # Might be present

    def __contains__(self, item: str) -> bool:
        """Allow 'item in bloom_filter' syntax"""
        return self.contains(item)

    def get_stats(self) -> Dict[str, Any]:
        """Get Bloom filter statistics"""
        bits_set = sum(bin(byte).count("1") for byte in self.bit_array)
        fill_ratio = bits_set / self.size

        # Estimate actual false positive rate
        # p ≈ (1 - e^(-k*n/m))^k
        import math

        if self.items_added > 0:
            actual_fp_rate = (
                1 - math.exp(-self.hash_count * self.items_added / self.size)
            ) ** self.hash_count
        else:
            actual_fp_rate = 0.0

        return {
            "size_bits": self.size,
            "size_mb": self.size / 8 / 1024 / 1024,
            "hash_count": self.hash_count,
            "items_added": self.items_added,
            "bits_set": bits_set,
            "fill_ratio": fill_ratio,
            "expected_fp_rate": self.false_positive_rate,
            "estimated_fp_rate": actual_fp_rate,
        }


class LocalitySensitiveHash:
    """
    Locality-Sensitive Hashing (LSH) for near-duplicate detection

    LSH maps similar items to the same buckets with high probability,
    enabling fast similarity search without comparing all pairs.

    Uses MinHash with banding technique for Jaccard similarity.
    """

    def __init__(
        self, num_perm: int = 128, num_bands: int = 16, rows_per_band: int = 8
    ):
        """
        Initialize LSH

        Args:
            num_perm: Number of permutations for MinHash (higher = more accurate)
            num_bands: Number of bands for banding technique
            rows_per_band: Rows per band (num_perm = num_bands * rows_per_band)
        """
        self.num_perm = num_perm
        self.num_bands = num_bands
        self.rows_per_band = rows_per_band

        assert (
            num_perm == num_bands * rows_per_band
        ), "num_perm must equal num_bands * rows_per_band"

        # Hash buckets for each band
        self.buckets: List[Dict[int, Set[str]]] = [
            defaultdict(set) for _ in range(num_bands)
        ]

        # Store signatures
        self.signatures: Dict[str, List[int]] = {}

        self.logger = logging.getLogger(__name__)
        self.logger.debug(
            f"LSH initialized: num_perm={num_perm}, "
            f"num_bands={num_bands}, rows_per_band={rows_per_band}"
        )

    def _minhash_signature(self, shingles: Set[str]) -> List[int]:
        """
        Compute MinHash signature for a set of shingles

        Args:
            shingles: Set of shingles (e.g., 4-grams from text)

        Returns:
            MinHash signature (list of hash values)
        """
        import sys

        signature = [sys.maxsize] * self.num_perm

        for shingle in shingles:
            for i in range(self.num_perm):
                # Use different seeds for each permutation
                hash_value = mmh3.hash(shingle, seed=i) & 0x7FFFFFFF  # Keep positive
                signature[i] = min(signature[i], hash_value)

        return signature

    def _get_shingles(self, data: bytes, k: int = 4) -> Set[str]:
        """
        Generate k-shingles from data

        Args:
            data: Input data
            k: Shingle size in bytes

        Returns:
            Set of shingles
        """
        shingles = set()
        for i in range(len(data) - k + 1):
            shingle = data[i : i + k].hex()
            shingles.add(shingle)

        return shingles

    def add(self, item_id: str, data: bytes):
        """
        Add an item to the LSH index

        Args:
            item_id: Unique identifier for the item
            data: Item data
        """
        # Generate shingles
        shingles = self._get_shingles(data)

        if not shingles:
            return

        # Compute MinHash signature
        signature = self._minhash_signature(shingles)
        self.signatures[item_id] = signature

        # Add to buckets (banding)
        for band_idx in range(self.num_bands):
            start = band_idx * self.rows_per_band
            end = start + self.rows_per_band
            band_sig = tuple(signature[start:end])

            # Hash the band signature to get bucket
            bucket_hash = hash(band_sig)
            self.buckets[band_idx][bucket_hash].add(item_id)

    def query(self, data: bytes, threshold: float = 0.5) -> List[Tuple[str, float]]:
        """
        Find similar items using LSH

        Args:
            data: Query data
            threshold: Similarity threshold (0.0 to 1.0)

        Returns:
            List of (item_id, similarity) tuples for candidates
        """
        # Generate shingles and signature
        shingles = self._get_shingles(data)
        if not shingles:
            return []

        signature = self._minhash_signature(shingles)

        # Find candidate items
        candidates = set()
        for band_idx in range(self.num_bands):
            start = band_idx * self.rows_per_band
            end = start + self.rows_per_band
            band_sig = tuple(signature[start:end])

            bucket_hash = hash(band_sig)
            candidates.update(self.buckets[band_idx].get(bucket_hash, set()))

        # Compute actual Jaccard similarity for candidates
        results = []
        for candidate_id in candidates:
            candidate_sig = self.signatures[candidate_id]
            similarity = self._jaccard_from_minhash(signature, candidate_sig)

            if similarity >= threshold:
                results.append((candidate_id, similarity))

        # Sort by similarity (descending)
        results.sort(key=lambda x: x[1], reverse=True)

        return results

    def _jaccard_from_minhash(self, sig1: List[int], sig2: List[int]) -> float:
        """Estimate Jaccard similarity from MinHash signatures"""
        if len(sig1) != len(sig2):
            return 0.0

        matches = sum(1 for a, b in zip(sig1, sig2) if a == b)
        return matches / len(sig1)

    def get_stats(self) -> Dict[str, Any]:
        """Get LSH statistics"""
        total_items = len(self.signatures)
        total_buckets = sum(len(band) for band in self.buckets)
        avg_bucket_size = sum(
            len(items) for band in self.buckets for items in band.values()
        ) / max(1, total_buckets)

        return {
            "total_items": total_items,
            "num_bands": self.num_bands,
            "rows_per_band": self.rows_per_band,
            "total_buckets": total_buckets,
            "avg_bucket_size": avg_bucket_size,
            "num_permutations": self.num_perm,
        }


# Convenience functions
def find_partial_duplicates(
    file_paths: List[Path],
    similarity_threshold: float = 0.8,
    min_chunk_size: int = 4 * 1024,
    avg_chunk_size: int = 16 * 1024,
) -> List[Tuple[Path, Path, float]]:
    """
    Find partial duplicates among files using CDC

    Args:
        file_paths: List of file paths to compare
        similarity_threshold: Minimum similarity to consider partial duplicate
        min_chunk_size: Minimum CDC chunk size
        avg_chunk_size: Average CDC chunk size

    Returns:
        List of (file1, file2, similarity) tuples
    """
    chunker = ContentDefinedChunker(
        min_chunk_size=min_chunk_size, avg_chunk_size=avg_chunk_size
    )

    # Chunk all files
    file_chunks = {}
    for path in file_paths:
        try:
            chunks = chunker.chunk_file(path)
            file_chunks[path] = chunks
        except Exception as e:
            logging.warning(f"Failed to chunk {path}: {e}")

    # Find similar pairs
    results = []
    paths = list(file_chunks.keys())

    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            path1, path2 = paths[i], paths[j]
            chunks1, chunks2 = file_chunks[path1], file_chunks[path2]

            _, _, similarity = chunker.find_common_chunks(chunks1, chunks2)

            if similarity >= similarity_threshold:
                results.append((path1, path2, similarity))

    return results


if __name__ == "__main__":
    # Demo and testing
    import sys

    print("Advanced Deduplication Algorithms Demo\n")
    print("=" * 60)

    # Demo CDC
    print("\n1. Content-Defined Chunking (CDC)")
    print("-" * 60)

    chunker = ContentDefinedChunker()
    test_data = b"Hello World! " * 1000
    chunks = chunker.chunk_data(test_data)

    print(f"Data size: {len(test_data)} bytes")
    print(f"Chunks: {len(chunks)}")
    print(
        f"Average chunk size: {sum(size for _, size, _ in chunks) / len(chunks):.0f} bytes"
    )

    # Demo Bloom Filter
    print("\n2. Bloom Filter")
    print("-" * 60)

    bloom = BloomFilter(expected_items=10000, false_positive_rate=0.01)

    # Add items
    for i in range(1000):
        bloom.add(f"file_{i}.txt")

    stats = bloom.get_stats()
    print(f"Items added: {stats['items_added']}")
    print(f"Size: {stats['size_mb']:.2f} MB")
    print(f"Fill ratio: {stats['fill_ratio']:.2%}")
    print(f"Estimated FP rate: {stats['estimated_fp_rate']:.4%}")

    # Test membership
    print(f"\n'file_500.txt' in filter: {bloom.contains('file_500.txt')}")
    print(f"'nonexistent.txt' in filter: {bloom.contains('nonexistent.txt')}")

    # Demo LSH
    print("\n3. Locality-Sensitive Hashing (LSH)")
    print("-" * 60)

    lsh = LocalitySensitiveHash(num_perm=128, num_bands=16, rows_per_band=8)

    # Add similar documents
    doc1 = b"The quick brown fox jumps over the lazy dog"
    doc2 = b"The quick brown fox jumps over a lazy dog"  # Similar
    doc3 = b"Completely different content here"

    lsh.add("doc1", doc1)
    lsh.add("doc2", doc2)
    lsh.add("doc3", doc3)

    # Query
    results = lsh.query(doc1, threshold=0.3)
    print(f"\nSimilar to doc1:")
    for item_id, similarity in results:
        print(f"  {item_id}: {similarity:.2%}")

    stats = lsh.get_stats()
    print(f"\nLSH Stats:")
    print(f"  Total items: {stats['total_items']}")
    print(f"  Total buckets: {stats['total_buckets']}")

    print("\n" + "=" * 60)
