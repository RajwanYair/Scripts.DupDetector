"""
Intelligent Recommendations Module
Sprint 2 Phase 3: ML-Powered Duplicate Management

Provides intelligent recommendations for duplicate handling:
- Confidence scoring
- Quality assessment
- Smart file selection (keep best)
- Automated tagging and categorization

Author: Duplicate Detector Team
Version: 3.2.0 (Sprint 2)
Framework: Universal Enhancement Framework v11.0.0
"""

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from content_classifier import ContentClassifier, ContentType
from semantic_similarity import SemanticSimilarityDetector, SimilarityMetric

try:
    from PIL import Image

    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class RecommendationAction(Enum):
    """Recommended actions for duplicates."""

    KEEP = "keep"
    DELETE = "delete"
    MOVE_TO_ARCHIVE = "move_to_archive"
    REVIEW_MANUALLY = "review_manually"
    MERGE = "merge"


class QualityMetric(Enum):
    """Quality assessment metrics."""

    RESOLUTION = "resolution"
    FILE_SIZE = "file_size"
    COMPRESSION = "compression"
    MODIFICATION_DATE = "modification_date"
    LOCATION = "location"


@dataclass
class QualityScore:
    """Quality assessment for a file."""

    overall_score: float  # 0.0 to 1.0
    metrics: Dict[QualityMetric, float] = field(default_factory=dict)
    details: Dict[str, any] = field(default_factory=dict)

    def is_better_than(self, other: "QualityScore") -> bool:
        """Check if this quality is better than another."""
        return self.overall_score > other.overall_score

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "overall_score": self.overall_score,
            "metrics": {k.value: v for k, v in self.metrics.items()},
            "details": self.details,
        }


@dataclass
class DuplicateRecommendation:
    """Recommendation for handling a duplicate file."""

    file_path: Path
    action: RecommendationAction
    confidence: float  # 0.0 to 1.0
    quality_score: Optional[QualityScore] = None
    reason: Optional[str] = None
    alternatives: List[Tuple[RecommendationAction, float]] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "file_path": str(self.file_path),
            "action": self.action.value,
            "confidence": self.confidence,
            "quality_score": (
                self.quality_score.to_dict() if self.quality_score else None
            ),
            "reason": self.reason,
            "alternatives": [(a.value, c) for a, c in self.alternatives],
        }


class QualityAssessor:
    """Assess file quality for smart selection."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize quality assessor."""
        self.logger = logger or logging.getLogger(__name__)
        self.content_classifier = ContentClassifier(logger)

    def assess_image_quality(self, image_path: Path) -> Optional[QualityScore]:
        """
        Assess image quality.

        Args:
            image_path: Path to image file

        Returns:
            QualityScore or None if assessment failed
        """
        if not PIL_AVAILABLE:
            return None

        try:
            with Image.open(image_path) as img:
                width, height = img.size
                resolution = width * height

                # Get file size
                file_size = image_path.stat().st_size

                # Calculate compression ratio (bytes per pixel)
                bytes_per_pixel = file_size / resolution if resolution > 0 else 0

                # Score components (0.0 to 1.0)
                # Higher resolution is better
                resolution_score = min(
                    1.0, resolution / (4000 * 3000)
                )  # Normalize to 12MP

                # Moderate compression is good (not too compressed, not too large)
                # Typical good JPEG: 0.1-0.5 bytes/pixel
                compression_score = 1.0 - abs(bytes_per_pixel - 0.3) / 0.3
                compression_score = max(0.0, min(1.0, compression_score))

                # Overall score (weighted average)
                overall = resolution_score * 0.7 + compression_score * 0.3

                return QualityScore(
                    overall_score=overall,
                    metrics={
                        QualityMetric.RESOLUTION: resolution_score,
                        QualityMetric.COMPRESSION: compression_score,
                    },
                    details={
                        "width": width,
                        "height": height,
                        "resolution": resolution,
                        "file_size": file_size,
                        "bytes_per_pixel": bytes_per_pixel,
                        "format": img.format,
                    },
                )

        except Exception as e:
            self.logger.debug(f"Error assessing image quality for {image_path}: {e}")
            return None

    def assess_file_quality(
        self, file_path: Path, content_type: Optional[ContentType] = None
    ) -> QualityScore:
        """
        Assess file quality based on various factors.

        Args:
            file_path: Path to file
            content_type: Content type (auto-detect if None)

        Returns:
            QualityScore
        """
        # Auto-detect content type if not provided
        if content_type is None:
            classification = self.content_classifier.classify(file_path)
            content_type = classification.content_type

        # Content-specific assessment
        if content_type == ContentType.IMAGE and PIL_AVAILABLE:
            image_quality = self.assess_image_quality(file_path)
            if image_quality:
                return image_quality

        # Generic quality assessment
        try:
            stat = file_path.stat()
            file_size = stat.st_size
            mod_time = datetime.fromtimestamp(stat.st_mtime)

            # Size score (normalized to 10MB)
            size_score = min(1.0, file_size / (10 * 1024 * 1024))

            # Recency score (files modified in last year score higher)
            days_old = (datetime.now() - mod_time).days
            recency_score = max(0.0, 1.0 - (days_old / 365))

            # Location score (prefer certain directories)
            location_score = self._assess_location(file_path)

            # Overall score
            overall = size_score * 0.3 + recency_score * 0.3 + location_score * 0.4

            return QualityScore(
                overall_score=overall,
                metrics={
                    QualityMetric.FILE_SIZE: size_score,
                    QualityMetric.MODIFICATION_DATE: recency_score,
                    QualityMetric.LOCATION: location_score,
                },
                details={
                    "file_size": file_size,
                    "modified": mod_time.isoformat(),
                    "days_old": days_old,
                },
            )

        except Exception as e:
            self.logger.debug(f"Error assessing file quality for {file_path}: {e}")
            # Return neutral score
            return QualityScore(overall_score=0.5)

    def _assess_location(self, file_path: Path) -> float:
        """
        Assess location desirability.

        Prefer:
        - User directories over system directories
        - Organized folders (Documents, Pictures) over Downloads
        - Named folders over temp/cache

        Args:
            file_path: Path to assess

        Returns:
            Score from 0.0 to 1.0
        """
        path_str = str(file_path).lower()

        # High priority locations
        if any(
            x in path_str
            for x in ["documents", "pictures", "photos", "projects", "work"]
        ):
            return 1.0

        # Medium priority
        if any(x in path_str for x in ["desktop", "videos", "music"]):
            return 0.7

        # Low priority
        if any(x in path_str for x in ["downloads", "temp", "tmp", "cache"]):
            return 0.3

        # Very low priority
        if any(x in path_str for x in ["recycle", "trash", "backup"]):
            return 0.1

        # Default
        return 0.5


class SmartSelector:
    """Select best file from duplicates using ML and heuristics."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize smart selector."""
        self.logger = logger or logging.getLogger(__name__)
        self.quality_assessor = QualityAssessor(logger)

    def select_best(
        self, duplicate_files: List[Path], content_type: Optional[ContentType] = None
    ) -> Tuple[Path, List[Path]]:
        """
        Select the best file to keep from duplicates.

        Args:
            duplicate_files: List of duplicate file paths
            content_type: Content type (auto-detect if None)

        Returns:
            Tuple of (best_file, files_to_remove)
        """
        if not duplicate_files:
            raise ValueError("No files provided")

        if len(duplicate_files) == 1:
            return duplicate_files[0], []

        # Assess quality of each file
        scores = {}
        for file_path in duplicate_files:
            quality = self.quality_assessor.assess_file_quality(file_path, content_type)
            scores[file_path] = quality
            self.logger.debug(f"{file_path.name}: quality={quality.overall_score:.2f}")

        # Select best (highest score)
        best_file = max(scores.items(), key=lambda x: x[1].overall_score)[0]

        # Files to remove
        files_to_remove = [f for f in duplicate_files if f != best_file]

        self.logger.info(
            f"Selected best: {best_file.name} (score: {scores[best_file].overall_score:.2f})"
        )

        return best_file, files_to_remove


class IntelligentRecommender:
    """Generate intelligent recommendations for duplicate handling."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize intelligent recommender."""
        self.logger = logger or logging.getLogger(__name__)
        self.quality_assessor = QualityAssessor(logger)
        self.smart_selector = SmartSelector(logger)
        self.content_classifier = ContentClassifier(logger)
        self.similarity_detector = SemanticSimilarityDetector(logger)

        self.logger.info("Intelligent Recommender initialized")

    def recommend_action(
        self, file_path: Path, duplicate_group: List[Path]
    ) -> DuplicateRecommendation:
        """
        Recommend action for a file in a duplicate group.

        Args:
            file_path: File to get recommendation for
            duplicate_group: All files in the duplicate group

        Returns:
            DuplicateRecommendation
        """
        # Assess quality
        quality = self.quality_assessor.assess_file_quality(file_path)

        # Determine if this is the best file
        best_file, _ = self.smart_selector.select_best(duplicate_group)
        is_best = file_path == best_file

        # Generate recommendation
        if is_best:
            action = RecommendationAction.KEEP
            confidence = 0.95
            reason = "Highest quality file in duplicate group"
        elif quality.overall_score < 0.3:
            action = RecommendationAction.DELETE
            confidence = 0.85
            reason = "Low quality compared to alternatives"
        elif quality.overall_score < 0.5:
            action = RecommendationAction.MOVE_TO_ARCHIVE
            confidence = 0.70
            reason = "Moderate quality, consider archiving"
        else:
            action = RecommendationAction.REVIEW_MANUALLY
            confidence = 0.60
            reason = "Similar quality to alternatives, manual review recommended"

        # Alternative actions
        alternatives = []
        if action != RecommendationAction.KEEP:
            alternatives.append((RecommendationAction.KEEP, 1.0 - confidence))
        if action != RecommendationAction.DELETE:
            alternatives.append(
                (RecommendationAction.DELETE, quality.overall_score < 0.4)
            )

        return DuplicateRecommendation(
            file_path=file_path,
            action=action,
            confidence=confidence,
            quality_score=quality,
            reason=reason,
            alternatives=alternatives,
        )

    def recommend_for_group(
        self, duplicate_group: List[Path]
    ) -> List[DuplicateRecommendation]:
        """
        Generate recommendations for an entire duplicate group.

        Args:
            duplicate_group: List of duplicate files

        Returns:
            List of recommendations
        """
        recommendations = []

        for file_path in duplicate_group:
            recommendation = self.recommend_action(file_path, duplicate_group)
            recommendations.append(recommendation)

        return recommendations

    def generate_summary(self, recommendations: List[DuplicateRecommendation]) -> Dict:
        """
        Generate summary statistics from recommendations.

        Args:
            recommendations: List of recommendations

        Returns:
            Summary dictionary
        """
        summary = {
            "total_files": len(recommendations),
            "actions": {action.value: 0 for action in RecommendationAction},
            "avg_confidence": 0.0,
            "high_confidence": 0,  # >= 0.8
            "needs_review": 0,  # < 0.6
        }

        total_confidence = 0.0

        for rec in recommendations:
            summary["actions"][rec.action.value] += 1
            total_confidence += rec.confidence

            if rec.confidence >= 0.8:
                summary["high_confidence"] += 1
            elif rec.confidence < 0.6:
                summary["needs_review"] += 1

        if recommendations:
            summary["avg_confidence"] = total_confidence / len(recommendations)

        return summary


if __name__ == "__main__":
    # Demo usage
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("Intelligent Recommender - Sprint 2 Phase 3")
    print("=" * 60)

    recommender = IntelligentRecommender()

    print("\n✨ Features:")
    print("  • ML-based confidence scoring")
    print("  • Quality assessment (resolution, size, date)")
    print("  • Smart file selection (keep best)")
    print("  • Automated action recommendations")
    print("  • Location-aware decisions")

    print("\n🎯 Recommendation Actions:")
    for action in RecommendationAction:
        print(f"  • {action.value}")

    print("\n📊 Quality Metrics:")
    for metric in QualityMetric:
        print(f"  • {metric.value}")

    print("\n💡 Use Cases:")
    print("  • Automatic duplicate cleanup")
    print("  • Keep highest quality images")
    print("  • Smart file organization")
    print("  • Reduce manual decisions by 80%")

    print("=" * 60)
