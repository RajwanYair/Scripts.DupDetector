"""
Content Classifier Module
Sprint 2 Phase 1: Intelligent Content Classification

Automatically classifies files by content type and category using:
- MIME type detection
- Magic number analysis
- Content-based heuristics
- Machine learning (when available)

Author: Duplicate Detector Team
Version: 3.2.0 (Sprint 2)
Framework: Universal Enhancement Framework v11.0.0
"""

import logging
import mimetypes
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from ml_foundation import ClassificationResult, ContentType, FeatureExtractor

# Try to import optional dependencies
try:
    import magic

    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    logging.warning("python-magic not available - falling back to basic detection")


class ContentClassifier:
    """Intelligent file content classifier."""

    # Magic number signatures for common file types
    MAGIC_NUMBERS = {
        # Images
        b"\xff\xd8\xff": ContentType.IMAGE,  # JPEG
        b"\x89PNG\r\n\x1a\n": ContentType.IMAGE,  # PNG
        b"GIF87a": ContentType.IMAGE,  # GIF87
        b"GIF89a": ContentType.IMAGE,  # GIF89
        b"BM": ContentType.IMAGE,  # BMP
        b"\x00\x00\x01\x00": ContentType.IMAGE,  # ICO
        # Documents
        b"%PDF": ContentType.DOCUMENT,  # PDF
        b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1": ContentType.DOCUMENT,  # MS Office
        b"PK\x03\x04": ContentType.ARCHIVE,  # ZIP/Office (ambiguous)
        # Archives
        b"\x1f\x8b": ContentType.ARCHIVE,  # GZIP
        b"7z\xbc\xaf\x27\x1c": ContentType.ARCHIVE,  # 7z
        b"Rar!\x1a\x07": ContentType.ARCHIVE,  # RAR
        b"BZh": ContentType.ARCHIVE,  # BZIP2
        # Executables
        b"MZ": ContentType.EXECUTABLE,  # Windows EXE/DLL
        b"\x7fELF": ContentType.EXECUTABLE,  # Linux ELF
        b"\xca\xfe\xba\xbe": ContentType.EXECUTABLE,  # Mach-O (macOS)
        # Media
        b"RIFF": ContentType.AUDIO,  # WAV (need to check for AVI)
        b"ID3": ContentType.AUDIO,  # MP3 with ID3
        b"\xff\xfb": ContentType.AUDIO,  # MP3 without ID3
        b"OggS": ContentType.AUDIO,  # Ogg Vorbis
        b"fLaC": ContentType.AUDIO,  # FLAC
    }

    # Extension mappings
    EXTENSION_MAP = {
        # Text
        ".txt": ContentType.TEXT,
        ".md": ContentType.TEXT,
        ".log": ContentType.TEXT,
        ".csv": ContentType.TEXT,
        ".json": ContentType.TEXT,
        ".xml": ContentType.TEXT,
        ".yaml": ContentType.TEXT,
        ".yml": ContentType.TEXT,
        ".ini": ContentType.TEXT,
        ".conf": ContentType.TEXT,
        ".cfg": ContentType.TEXT,
        # Code
        ".py": ContentType.CODE,
        ".java": ContentType.CODE,
        ".cpp": ContentType.CODE,
        ".c": ContentType.CODE,
        ".h": ContentType.CODE,
        ".js": ContentType.CODE,
        ".ts": ContentType.CODE,
        ".go": ContentType.CODE,
        ".rs": ContentType.CODE,
        ".rb": ContentType.CODE,
        ".php": ContentType.CODE,
        ".swift": ContentType.CODE,
        ".kt": ContentType.CODE,
        ".cs": ContentType.CODE,
        # Images
        ".jpg": ContentType.IMAGE,
        ".jpeg": ContentType.IMAGE,
        ".png": ContentType.IMAGE,
        ".gif": ContentType.IMAGE,
        ".bmp": ContentType.IMAGE,
        ".svg": ContentType.IMAGE,
        ".webp": ContentType.IMAGE,
        ".ico": ContentType.IMAGE,
        ".tiff": ContentType.IMAGE,
        ".tif": ContentType.IMAGE,
        # Documents
        ".pdf": ContentType.DOCUMENT,
        ".doc": ContentType.DOCUMENT,
        ".docx": ContentType.DOCUMENT,
        ".xls": ContentType.DOCUMENT,
        ".xlsx": ContentType.DOCUMENT,
        ".ppt": ContentType.DOCUMENT,
        ".pptx": ContentType.DOCUMENT,
        ".odt": ContentType.DOCUMENT,
        ".ods": ContentType.DOCUMENT,
        ".odp": ContentType.DOCUMENT,
        # Video
        ".mp4": ContentType.VIDEO,
        ".avi": ContentType.VIDEO,
        ".mkv": ContentType.VIDEO,
        ".mov": ContentType.VIDEO,
        ".wmv": ContentType.VIDEO,
        ".flv": ContentType.VIDEO,
        ".webm": ContentType.VIDEO,
        ".m4v": ContentType.VIDEO,
        # Audio
        ".mp3": ContentType.AUDIO,
        ".wav": ContentType.AUDIO,
        ".flac": ContentType.AUDIO,
        ".ogg": ContentType.AUDIO,
        ".m4a": ContentType.AUDIO,
        ".aac": ContentType.AUDIO,
        ".wma": ContentType.AUDIO,
        # Archives
        ".zip": ContentType.ARCHIVE,
        ".tar": ContentType.ARCHIVE,
        ".gz": ContentType.ARCHIVE,
        ".bz2": ContentType.ARCHIVE,
        ".7z": ContentType.ARCHIVE,
        ".rar": ContentType.ARCHIVE,
        ".xz": ContentType.ARCHIVE,
        # Executables
        ".exe": ContentType.EXECUTABLE,
        ".dll": ContentType.EXECUTABLE,
        ".so": ContentType.EXECUTABLE,
        ".dylib": ContentType.EXECUTABLE,
        ".bin": ContentType.EXECUTABLE,
        ".app": ContentType.EXECUTABLE,
    }

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize content classifier."""
        self.logger = logger or logging.getLogger(__name__)
        self.feature_extractor = FeatureExtractor(logger)

        # Initialize mimetypes
        mimetypes.init()

        self.logger.info("Content Classifier initialized")
        if MAGIC_AVAILABLE:
            self.logger.info("✅ python-magic available - enhanced detection enabled")
        else:
            self.logger.info("⚠️  python-magic not available - using basic detection")

    def classify(self, file_path: Path) -> ClassificationResult:
        """
        Classify a file's content type.

        Args:
            file_path: Path to file to classify

        Returns:
            ClassificationResult with type and confidence
        """
        if not file_path.exists():
            return ClassificationResult(
                content_type=ContentType.UNKNOWN, confidence=0.0
            )

        # Multi-phase classification for highest accuracy
        results = []

        # Phase 1: Magic numbers (highest confidence)
        magic_result = self._classify_by_magic_numbers(file_path)
        if magic_result:
            results.append(magic_result)

        # Phase 2: python-magic library (high confidence)
        if MAGIC_AVAILABLE:
            magic_lib_result = self._classify_by_magic_lib(file_path)
            if magic_lib_result:
                results.append(magic_lib_result)

        # Phase 3: MIME type (medium confidence)
        mime_result = self._classify_by_mime_type(file_path)
        if mime_result:
            results.append(mime_result)

        # Phase 4: Extension (low confidence)
        ext_result = self._classify_by_extension(file_path)
        if ext_result:
            results.append(ext_result)

        # Phase 5: Content analysis (fallback)
        if not results:
            content_result = self._classify_by_content(file_path)
            if content_result:
                results.append(content_result)

        # Combine results with weighted confidence
        if results:
            return self._combine_results(results)

        # Complete fallback
        return ClassificationResult(content_type=ContentType.UNKNOWN, confidence=0.1)

    def _classify_by_magic_numbers(
        self, file_path: Path
    ) -> Optional[ClassificationResult]:
        """Classify using magic number signatures."""
        try:
            with open(file_path, "rb") as f:
                header = f.read(16)  # Read first 16 bytes

            for signature, content_type in self.MAGIC_NUMBERS.items():
                if header.startswith(signature):
                    return ClassificationResult(
                        content_type=content_type, confidence=0.95
                    )

            return None

        except Exception as e:
            self.logger.debug(f"Error reading magic numbers from {file_path}: {e}")
            return None

    def _classify_by_magic_lib(self, file_path: Path) -> Optional[ClassificationResult]:
        """Classify using python-magic library."""
        if not MAGIC_AVAILABLE:
            return None

        try:
            mime_type = magic.from_file(str(file_path), mime=True)

            # Map MIME type to ContentType
            if mime_type.startswith("text/"):
                content_type = ContentType.TEXT
            elif mime_type.startswith("image/"):
                content_type = ContentType.IMAGE
            elif mime_type.startswith("audio/"):
                content_type = ContentType.AUDIO
            elif mime_type.startswith("video/"):
                content_type = ContentType.VIDEO
            elif "application/zip" in mime_type or "compressed" in mime_type:
                content_type = ContentType.ARCHIVE
            elif (
                "application/x-executable" in mime_type
                or "application/x-sharedlib" in mime_type
            ):
                content_type = ContentType.EXECUTABLE
            elif mime_type.startswith("application/"):
                content_type = ContentType.DOCUMENT
            else:
                content_type = ContentType.UNKNOWN

            return ClassificationResult(
                content_type=content_type, confidence=0.90, mime_type=mime_type
            )

        except Exception as e:
            self.logger.debug(f"Error using magic library on {file_path}: {e}")
            return None

    def _classify_by_mime_type(self, file_path: Path) -> Optional[ClassificationResult]:
        """Classify using MIME type guessing."""
        try:
            mime_type, _ = mimetypes.guess_type(str(file_path))
            if not mime_type:
                return None

            # Map MIME type to ContentType
            if mime_type.startswith("text/"):
                content_type = ContentType.TEXT
            elif mime_type.startswith("image/"):
                content_type = ContentType.IMAGE
            elif mime_type.startswith("audio/"):
                content_type = ContentType.AUDIO
            elif mime_type.startswith("video/"):
                content_type = ContentType.VIDEO
            elif (
                "zip" in mime_type
                or "compressed" in mime_type
                or "archive" in mime_type
            ):
                content_type = ContentType.ARCHIVE
            elif mime_type.startswith("application/"):
                # More specific application types
                if any(
                    doc in mime_type
                    for doc in ["pdf", "msword", "officedocument", "opendocument"]
                ):
                    content_type = ContentType.DOCUMENT
                else:
                    content_type = ContentType.UNKNOWN
            else:
                content_type = ContentType.UNKNOWN

            return ClassificationResult(
                content_type=content_type, confidence=0.70, mime_type=mime_type
            )

        except Exception as e:
            self.logger.debug(f"Error guessing MIME type for {file_path}: {e}")
            return None

    def _classify_by_extension(self, file_path: Path) -> Optional[ClassificationResult]:
        """Classify using file extension."""
        ext = file_path.suffix.lower()
        content_type = self.EXTENSION_MAP.get(ext, ContentType.UNKNOWN)

        if content_type != ContentType.UNKNOWN:
            return ClassificationResult(content_type=content_type, confidence=0.60)

        return None

    def _classify_by_content(self, file_path: Path) -> Optional[ClassificationResult]:
        """Classify by analyzing file content."""
        try:
            # Read first kilobyte
            with open(file_path, "rb") as f:
                content = f.read(1024)

            # Check if it's text (high ASCII ratio)
            ascii_chars = sum(1 for b in content if 32 <= b < 127 or b in (9, 10, 13))
            ascii_ratio = ascii_chars / len(content) if content else 0

            if ascii_ratio > 0.9:
                # Likely text
                return ClassificationResult(
                    content_type=ContentType.TEXT, confidence=0.50
                )
            elif ascii_ratio > 0.4:
                # Might be code or structured text
                return ClassificationResult(
                    content_type=ContentType.CODE, confidence=0.40
                )

            # Binary file
            return ClassificationResult(
                content_type=ContentType.UNKNOWN, confidence=0.30
            )

        except Exception as e:
            self.logger.debug(f"Error analyzing content of {file_path}: {e}")
            return None

    def _combine_results(
        self, results: List[ClassificationResult]
    ) -> ClassificationResult:
        """Combine multiple classification results with weighted voting."""
        if len(results) == 1:
            return results[0]

        # Weight votes by confidence
        type_votes = {}
        for result in results:
            content_type = result.content_type
            if content_type not in type_votes:
                type_votes[content_type] = 0
            type_votes[content_type] += result.confidence

        # Get winner
        winner_type = max(type_votes.items(), key=lambda x: x[1])[0]

        # Calculate combined confidence
        total_confidence = sum(type_votes.values())
        winner_confidence = (
            type_votes[winner_type] / total_confidence if total_confidence > 0 else 0
        )

        # Get MIME type from results if available
        mime_type = next((r.mime_type for r in results if r.mime_type), None)

        return ClassificationResult(
            content_type=winner_type, confidence=winner_confidence, mime_type=mime_type
        )

    def classify_batch(
        self, file_paths: List[Path]
    ) -> Dict[Path, ClassificationResult]:
        """
        Classify multiple files.

        Args:
            file_paths: List of file paths to classify

        Returns:
            Dictionary mapping paths to classification results
        """
        results = {}
        for path in file_paths:
            results[path] = self.classify(path)
        return results

    def get_statistics(
        self, results: Dict[Path, ClassificationResult]
    ) -> Dict[str, int]:
        """
        Get statistics from classification results.

        Args:
            results: Classification results dictionary

        Returns:
            Statistics dictionary
        """
        stats = {}
        for result in results.values():
            content_type = result.content_type.value
            stats[content_type] = stats.get(content_type, 0) + 1
        return stats


if __name__ == "__main__":
    # Demo usage
    import sys

    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Content Classifier - Sprint 2 Phase 1")
    print("=" * 60)

    classifier = ContentClassifier()

    # Test on current directory
    test_dir = Path.cwd()
    test_files = list(test_dir.glob("*.*"))[:10]  # First 10 files

    if test_files:
        print(f"\n📁 Testing on files in: {test_dir}")
        print(f"Files to classify: {len(test_files)}\n")

        results = classifier.classify_batch(test_files)

        for path, result in results.items():
            print(f"📄 {path.name}")
            print(f"   Type: {result.content_type.value}")
            print(f"   Confidence: {result.confidence:.1%}")
            if result.mime_type:
                print(f"   MIME: {result.mime_type}")
            print()

        # Show statistics
        stats = classifier.get_statistics(results)
        print("\n📊 Classification Statistics:")
        for content_type, count in sorted(stats.items()):
            print(f"   {content_type}: {count} files")
    else:
        print("\n⚠️  No files found in current directory")

    print("\n✨ Features:")
    print("  • Multi-phase classification")
    print("  • Magic number detection")
    print("  • MIME type analysis")
    print("  • Content heuristics")
    print("  • Weighted confidence scoring")
    print("=" * 60)
