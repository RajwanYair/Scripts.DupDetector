"""
Tests for Advanced Deduplication Algorithms

Tests CDC, Bloom filters, and LSH implementations.
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from advanced_dedup import (
    BloomFilter,
    ContentDefinedChunker,
    LocalitySensitiveHash,
    find_partial_duplicates,
)


class TestContentDefinedChunking:
    """Tests for CDC"""

    def test_basic_chunking(self):
        """Test basic CDC functionality"""
        chunker = ContentDefinedChunker(min_chunk_size=1024, avg_chunk_size=4096)

        # Create test data
        data = b"Hello World! " * 1000
        chunks = chunker.chunk_data(data)

        assert len(chunks) > 0, "Should produce chunks"
        assert all(
            offset >= 0 for offset, _, _ in chunks
        ), "Offsets should be non-negative"
        assert all(
            length > 0 for _, length, _ in chunks
        ), "Chunks should have positive length"
        assert all(len(hash) > 0 for _, _, hash in chunks), "Hashes should be non-empty"

        # Verify total size
        total_size = sum(length for _, length, _ in chunks)
        assert total_size == len(data), "Total chunk size should equal data size"

    def test_deterministic_chunking(self):
        """Test that chunking is deterministic"""
        chunker = ContentDefinedChunker()
        data = b"Deterministic test data " * 500

        chunks1 = chunker.chunk_data(data)
        chunks2 = chunker.chunk_data(data)

        assert chunks1 == chunks2, "Chunking should be deterministic"

    def test_chunk_sizes(self):
        """Test chunk size constraints"""
        min_size = 2048
        max_size = 16384

        chunker = ContentDefinedChunker(
            min_chunk_size=min_size, max_chunk_size=max_size
        )

        data = b"x" * 100000
        chunks = chunker.chunk_data(data)

        for _, length, _ in chunks:
            assert length >= min_size or length == len(
                data
            ), f"Chunk size {length} below minimum {min_size}"
            assert length <= max_size, f"Chunk size {length} exceeds maximum {max_size}"

    def test_similar_files(self):
        """Test detecting similar files"""
        chunker = ContentDefinedChunker()

        # Create similar data
        base_data = b"The quick brown fox jumps over the lazy dog. " * 100
        data1 = base_data
        data2 = b"INSERTED TEXT" + base_data  # Insertion at start

        chunks1 = chunker.chunk_data(data1)
        chunks2 = chunker.chunk_data(data2)

        common_bytes, total_bytes, similarity = chunker.find_common_chunks(
            chunks1, chunks2
        )

        assert similarity > 0.5, f"Should detect high similarity, got {similarity}"
        assert common_bytes > 0, "Should find common bytes"

    def test_empty_data(self):
        """Test with empty data"""
        chunker = ContentDefinedChunker()
        chunks = chunker.chunk_data(b"")

        assert len(chunks) == 0, "Empty data should produce no chunks"

    def test_file_chunking(self):
        """Test chunking files"""
        chunker = ContentDefinedChunker()

        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            test_data = b"File chunking test " * 500
            tmp.write(test_data)
            tmp_path = Path(tmp.name)

        try:
            chunks = chunker.chunk_file(tmp_path)

            assert len(chunks) > 0, "Should produce chunks from file"

            # Verify total size matches file
            total_size = sum(length for _, length, _ in chunks)
            assert total_size == len(
                test_data
            ), "Total chunk size should match file size"
        finally:
            tmp_path.unlink()


class TestBloomFilter:
    """Tests for Bloom filter"""

    def test_basic_functionality(self):
        """Test basic Bloom filter operations"""
        bloom = BloomFilter(expected_items=1000, false_positive_rate=0.01)

        # Add items
        items = [f"item_{i}" for i in range(100)]
        for item in items:
            bloom.add(item)

        # Check membership
        for item in items:
            assert item in bloom, f"{item} should be in filter"

        # Check non-members (some false positives expected)
        non_members = [f"not_item_{i}" for i in range(100)]
        false_positives = sum(1 for item in non_members if item in bloom)

        # Should have few false positives
        assert false_positives < 10, f"Too many false positives: {false_positives}"

    def test_no_false_negatives(self):
        """Test that there are no false negatives"""
        bloom = BloomFilter(expected_items=1000)

        items = [f"test_{i}" for i in range(500)]
        for item in items:
            bloom.add(item)

        # All added items should be found
        for item in items:
            assert item in bloom, f"False negative for {item}"

    def test_stats(self):
        """Test Bloom filter statistics"""
        bloom = BloomFilter(expected_items=1000)

        for i in range(500):
            bloom.add(f"item_{i}")

        stats = bloom.get_stats()

        assert stats["items_added"] == 500
        assert 0 < stats["fill_ratio"] < 1
        assert stats["size_bits"] > 0
        assert stats["hash_count"] > 0

    def test_large_dataset(self):
        """Test with larger dataset"""
        bloom = BloomFilter(expected_items=10000, false_positive_rate=0.001)

        # Add many items
        items = [f"large_{i}" for i in range(5000)]
        for item in items:
            bloom.add(item)

        # Verify all items present
        found = sum(1 for item in items if item in bloom)
        assert found == len(items), "All items should be found"

        # Check FP rate
        non_items = [f"non_{i}" for i in range(1000)]
        fps = sum(1 for item in non_items if item in bloom)
        fp_rate = fps / len(non_items)

        # Should be close to target FP rate
        assert fp_rate < 0.02, f"FP rate {fp_rate} too high"


class TestLocalitySensitiveHash:
    """Tests for LSH"""

    def test_basic_functionality(self):
        """Test basic LSH operations"""
        lsh = LocalitySensitiveHash(num_perm=128, num_bands=16, rows_per_band=8)

        # Add documents
        doc1 = b"The quick brown fox"
        doc2 = b"The quick brown dog"  # Similar
        doc3 = b"Completely different"

        lsh.add("doc1", doc1)
        lsh.add("doc2", doc2)
        lsh.add("doc3", doc3)

        # Query for similar
        results = lsh.query(doc1, threshold=0.1)

        assert len(results) > 0, "Should find similar documents"
        assert any(item_id == "doc1" for item_id, _ in results), "Should find itself"
        assert any(
            item_id == "doc2" for item_id, _ in results
        ), "Should find similar doc"

    def test_similarity_ordering(self):
        """Test that results are ordered by similarity"""
        lsh = LocalitySensitiveHash()

        base = b"The quick brown fox jumps"

        lsh.add("exact", base)
        lsh.add("similar", base + b" over")
        lsh.add("different", b"Completely unrelated content")

        results = lsh.query(base, threshold=0.0)

        # Results should be ordered by similarity (descending)
        similarities = [sim for _, sim in results]
        assert similarities == sorted(
            similarities, reverse=True
        ), "Results should be ordered by similarity"

    def test_threshold(self):
        """Test similarity threshold"""
        lsh = LocalitySensitiveHash()

        doc = b"Test document for threshold"
        lsh.add("doc", doc)

        # High threshold
        results_high = lsh.query(doc, threshold=0.9)

        # Low threshold
        results_low = lsh.query(doc, threshold=0.1)

        assert len(results_high) <= len(
            results_low
        ), "Higher threshold should return fewer results"

    def test_empty_data(self):
        """Test with empty data"""
        lsh = LocalitySensitiveHash()

        lsh.add("empty", b"")
        results = lsh.query(b"", threshold=0.5)

        # Should handle gracefully
        assert isinstance(results, list)

    def test_stats(self):
        """Test LSH statistics"""
        lsh = LocalitySensitiveHash()

        for i in range(10):
            lsh.add(f"doc_{i}", f"Document {i}".encode())

        stats = lsh.get_stats()

        assert stats["total_items"] == 10
        assert stats["num_bands"] > 0
        assert stats["total_buckets"] > 0


class TestPartialDuplicates:
    """Test finding partial duplicates"""

    def test_find_partial_duplicates(self):
        """Test finding partial duplicates among files"""
        # Create temporary files
        temp_dir = Path(tempfile.mkdtemp())

        try:
            # Create files with partial overlap
            base_content = b"Shared content block " * 100

            file1 = temp_dir / "file1.bin"
            file2 = temp_dir / "file2.bin"
            file3 = temp_dir / "file3.bin"

            file1.write_bytes(base_content)
            file2.write_bytes(b"PREFIX" + base_content + b"SUFFIX")  # Similar to file1
            file3.write_bytes(b"Completely different content " * 100)

            # Find partial duplicates
            results = find_partial_duplicates(
                [file1, file2, file3], similarity_threshold=0.7
            )

            # Should find file1 and file2 as similar
            assert len(results) > 0, "Should find partial duplicates"

            found_pair = False
            for path1, path2, similarity in results:
                if (path1 == file1 and path2 == file2) or (
                    path1 == file2 and path2 == file1
                ):
                    found_pair = True
                    assert (
                        similarity > 0.7
                    ), f"Similarity should be high, got {similarity}"

            assert found_pair, "Should find file1 and file2 as similar"

        finally:
            # Cleanup
            for file in temp_dir.glob("*"):
                file.unlink()
            temp_dir.rmdir()


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
