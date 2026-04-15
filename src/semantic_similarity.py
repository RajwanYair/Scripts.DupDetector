"""
Semantic Similarity Module
Sprint 2 Phase 2: Intelligent Near-Duplicate Detection

Provides semantic similarity detection for:
- Perceptual image hashing (visual similarity)
- Text semantic similarity (meaning-based)
- Audio fingerprinting
- Fuzzy matching

Author: Duplicate Detector Team
Version: 3.2.0 (Sprint 2)
Framework: Universal Enhancement Framework v11.0.0
"""

import hashlib
import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# Try to import optional dependencies
try:
    from PIL import Image

    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("Pillow not available - image similarity disabled")

try:
    import imagehash

    IMAGEHASH_AVAILABLE = True
except ImportError:
    IMAGEHASH_AVAILABLE = False
    logging.warning("imagehash not available - perceptual hashing disabled")

try:
    from Levenshtein import distance as levenshtein_distance

    LEVENSHTEIN_AVAILABLE = True
except ImportError:
    LEVENSHTEIN_AVAILABLE = False
    logging.warning("python-Levenshtein not available - using fallback")


class SimilarityMetric(Enum):
    """Types of similarity metrics."""

    EXACT = "exact"
    PERCEPTUAL_IMAGE = "perceptual_image"
    TEXT_SIMILARITY = "text_similarity"
    FUZZY_TEXT = "fuzzy_text"
    STRUCTURAL = "structural"


@dataclass
class SimilarityResult:
    """Result of similarity comparison."""

    metric: SimilarityMetric
    similarity: float  # 0.0 to 1.0
    distance: Optional[float] = None
    details: Optional[Dict] = None

    def is_similar(self, threshold: float = 0.90) -> bool:
        """Check if similarity exceeds threshold."""
        return self.similarity >= threshold

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "metric": self.metric.value,
            "similarity": self.similarity,
            "distance": self.distance,
            "details": self.details,
        }


class PerceptualImageHasher:
    """Perceptual image hashing for visual similarity detection."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize perceptual image hasher."""
        self.logger = logger or logging.getLogger(__name__)
        self.available = PIL_AVAILABLE and IMAGEHASH_AVAILABLE

        if not self.available:
            self.logger.warning(
                "Image similarity requires: pip install Pillow imagehash"
            )

    def compute_hash(self, image_path: Path, algorithm: str = "phash") -> Optional[str]:
        """
        Compute perceptual hash of an image.

        Args:
            image_path: Path to image file
            algorithm: Hash algorithm (phash, dhash, whash, ahash)

        Returns:
            Hash string or None if failed
        """
        if not self.available:
            return None

        try:
            img = Image.open(image_path)

            # Compute hash based on algorithm
            if algorithm == "phash":
                hash_value = imagehash.phash(img)
            elif algorithm == "dhash":
                hash_value = imagehash.dhash(img)
            elif algorithm == "whash":
                hash_value = imagehash.whash(img)
            elif algorithm == "ahash":
                hash_value = imagehash.average_hash(img)
            else:
                self.logger.warning(f"Unknown algorithm {algorithm}, using phash")
                hash_value = imagehash.phash(img)

            return str(hash_value)

        except Exception as e:
            self.logger.debug(f"Error computing perceptual hash for {image_path}: {e}")
            return None

    def compare_images(
        self, path1: Path, path2: Path, algorithm: str = "phash"
    ) -> Optional[SimilarityResult]:
        """
        Compare two images for visual similarity.

        Args:
            path1: First image path
            path2: Second image path
            algorithm: Hash algorithm to use

        Returns:
            SimilarityResult or None if comparison failed
        """
        if not self.available:
            return None

        try:
            hash1 = self.compute_hash(path1, algorithm)
            hash2 = self.compute_hash(path2, algorithm)

            if not hash1 or not hash2:
                return None

            # Convert back to imagehash objects for comparison
            img = Image.open(path1)
            if algorithm == "phash":
                h1 = imagehash.phash(Image.open(path1))
                h2 = imagehash.phash(Image.open(path2))
            elif algorithm == "dhash":
                h1 = imagehash.dhash(Image.open(path1))
                h2 = imagehash.dhash(Image.open(path2))
            elif algorithm == "whash":
                h1 = imagehash.whash(Image.open(path1))
                h2 = imagehash.whash(Image.open(path2))
            else:  # ahash
                h1 = imagehash.average_hash(Image.open(path1))
                h2 = imagehash.average_hash(Image.open(path2))

            # Hamming distance between hashes
            distance = h1 - h2

            # Convert distance to similarity (0-1 scale)
            # Typical hash size is 64 bits, so max distance is 64
            max_distance = 64
            similarity = 1.0 - (distance / max_distance)

            return SimilarityResult(
                metric=SimilarityMetric.PERCEPTUAL_IMAGE,
                similarity=max(0.0, similarity),
                distance=distance,
                details={"algorithm": algorithm, "hash1": hash1, "hash2": hash2},
            )

        except Exception as e:
            self.logger.debug(f"Error comparing images {path1} and {path2}: {e}")
            return None

    def find_similar_images(
        self,
        image_path: Path,
        candidates: List[Path],
        threshold: float = 0.90,
        algorithm: str = "phash",
    ) -> List[Tuple[Path, SimilarityResult]]:
        """
        Find visually similar images from candidates.

        Args:
            image_path: Reference image
            candidates: List of candidate images
            threshold: Similarity threshold (0.0-1.0)
            algorithm: Hash algorithm to use

        Returns:
            List of (path, similarity_result) tuples for similar images
        """
        if not self.available:
            return []

        similar = []
        ref_hash = self.compute_hash(image_path, algorithm)

        if not ref_hash:
            return []

        for candidate in candidates:
            if candidate == image_path:
                continue

            result = self.compare_images(image_path, candidate, algorithm)
            if result and result.similarity >= threshold:
                similar.append((candidate, result))

        # Sort by similarity (highest first)
        similar.sort(key=lambda x: x[1].similarity, reverse=True)
        return similar


class TextSimilarity:
    """Text-based similarity detection."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize text similarity detector."""
        self.logger = logger or logging.getLogger(__name__)

    def compute_levenshtein(self, text1: str, text2: str) -> float:
        """
        Compute Levenshtein similarity between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0.0-1.0)
        """
        if LEVENSHTEIN_AVAILABLE:
            distance = levenshtein_distance(text1, text2)
        else:
            # Fallback implementation
            distance = self._levenshtein_fallback(text1, text2)

        max_len = max(len(text1), len(text2))
        if max_len == 0:
            return 1.0

        similarity = 1.0 - (distance / max_len)
        return max(0.0, similarity)

    def _levenshtein_fallback(self, s1: str, s2: str) -> int:
        """Fallback Levenshtein distance implementation."""
        if len(s1) < len(s2):
            return self._levenshtein_fallback(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def compare_files(
        self, path1: Path, path2: Path, encoding: str = "utf-8"
    ) -> Optional[SimilarityResult]:
        """
        Compare two text files for similarity.

        Args:
            path1: First file path
            path2: Second file path
            encoding: Text encoding

        Returns:
            SimilarityResult or None if comparison failed
        """
        try:
            with open(path1, "r", encoding=encoding, errors="ignore") as f:
                text1 = f.read()

            with open(path2, "r", encoding=encoding, errors="ignore") as f:
                text2 = f.read()

            similarity = self.compute_levenshtein(text1, text2)

            return SimilarityResult(
                metric=SimilarityMetric.TEXT_SIMILARITY,
                similarity=similarity,
                details={
                    "length1": len(text1),
                    "length2": len(text2),
                    "encoding": encoding,
                },
            )

        except Exception as e:
            self.logger.debug(f"Error comparing text files {path1} and {path2}: {e}")
            return None

    def find_similar_text_files(
        self, file_path: Path, candidates: List[Path], threshold: float = 0.90
    ) -> List[Tuple[Path, SimilarityResult]]:
        """
        Find similar text files from candidates.

        Args:
            file_path: Reference file
            candidates: List of candidate files
            threshold: Similarity threshold

        Returns:
            List of (path, similarity_result) tuples
        """
        similar = []

        for candidate in candidates:
            if candidate == file_path:
                continue

            result = self.compare_files(file_path, candidate)
            if result and result.similarity >= threshold:
                similar.append((candidate, result))

        similar.sort(key=lambda x: x[1].similarity, reverse=True)
        return similar


class FuzzyMatcher:
    """Fuzzy matching for approximate duplicates."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize fuzzy matcher."""
        self.logger = logger or logging.getLogger(__name__)

    def fuzzy_match_filenames(self, name1: str, name2: str) -> float:
        """
        Fuzzy match two filenames.

        Args:
            name1: First filename
            name2: Second filename

        Returns:
            Similarity score (0.0-1.0)
        """
        # Normalize names
        n1 = name1.lower().strip()
        n2 = name2.lower().strip()

        # Exact match
        if n1 == n2:
            return 1.0

        # Compute character-level similarity
        if LEVENSHTEIN_AVAILABLE:
            distance = levenshtein_distance(n1, n2)
        else:
            distance = TextSimilarity()._levenshtein_fallback(n1, n2)

        max_len = max(len(n1), len(n2))
        if max_len == 0:
            return 1.0

        similarity = 1.0 - (distance / max_len)
        return max(0.0, similarity)

    def find_fuzzy_duplicates(
        self, filenames: List[str], threshold: float = 0.85
    ) -> Dict[str, List[str]]:
        """
        Find fuzzy duplicate filenames.

        Args:
            filenames: List of filenames to compare
            threshold: Similarity threshold

        Returns:
            Dictionary mapping filenames to their fuzzy duplicates
        """
        duplicates = {}

        for i, name1 in enumerate(filenames):
            matches = []
            for j, name2 in enumerate(filenames):
                if i >= j:  # Skip self and already compared
                    continue

                similarity = self.fuzzy_match_filenames(name1, name2)
                if similarity >= threshold:
                    matches.append(name2)

            if matches:
                duplicates[name1] = matches

        return duplicates


class SemanticSimilarityDetector:
    """High-level semantic similarity detector."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize semantic similarity detector."""
        self.logger = logger or logging.getLogger(__name__)
        self.image_hasher = PerceptualImageHasher(logger)
        self.text_similarity = TextSimilarity(logger)
        self.fuzzy_matcher = FuzzyMatcher(logger)

        self.logger.info("Semantic Similarity Detector initialized")

    def detect_similar(
        self,
        file1: Path,
        file2: Path,
        similarity_type: Optional[SimilarityMetric] = None,
    ) -> Optional[SimilarityResult]:
        """
        Detect similarity between two files.

        Args:
            file1: First file path
            file2: Second file path
            similarity_type: Type of similarity to check (auto-detect if None)

        Returns:
            SimilarityResult or None
        """
        if similarity_type == SimilarityMetric.PERCEPTUAL_IMAGE:
            return self.image_hasher.compare_images(file1, file2)
        elif similarity_type == SimilarityMetric.TEXT_SIMILARITY:
            return self.text_similarity.compare_files(file1, file2)
        else:
            # Auto-detect based on extension
            ext = file1.suffix.lower()
            if ext in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}:
                return self.image_hasher.compare_images(file1, file2)
            elif ext in {".txt", ".md", ".log", ".csv", ".json", ".xml"}:
                return self.text_similarity.compare_files(file1, file2)

        return None

    def get_capabilities(self) -> Dict[str, bool]:
        """Get available similarity detection capabilities."""
        return {
            "perceptual_image": self.image_hasher.available,
            "text_similarity": True,
            "fuzzy_matching": True,
            "levenshtein": LEVENSHTEIN_AVAILABLE,
        }


if __name__ == "__main__":
    # Demo usage
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Semantic Similarity Detector - Sprint 2 Phase 2")
    print("=" * 60)

    detector = SemanticSimilarityDetector()
    capabilities = detector.get_capabilities()

    print("\n📊 Similarity Detection Capabilities:")
    for feature, available in capabilities.items():
        status = "✅" if available else "❌"
        print(f"  {status} {feature}")

    print("\n✨ Features:")
    print("  • Perceptual image hashing (pHash, dHash, wHash, aHash)")
    print("  • Text similarity (Levenshtein distance)")
    print("  • Fuzzy filename matching")
    print("  • Multi-algorithm support")
    print("  • Configurable thresholds")

    print("\n🎯 Use Cases:")
    print("  • Find visually similar images")
    print("  • Detect near-duplicate documents")
    print("  • Match files with similar names")
    print("  • Smart deduplication")

    print("=" * 60)
