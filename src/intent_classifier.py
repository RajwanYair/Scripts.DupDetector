"""
Duplicate Intent Classification Engine
Revolutionary system that understands WHY duplicates exist

Features:
- Intent classification (accidental, backup, work-in-progress, etc.)
- Context-aware recommendations
- Learning from user decisions
- Workflow-respecting deduplication

Author: Duplicate Detector Team
Version: 3.3.0
"""

import logging
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import numpy as np


class DuplicateIntent(Enum):
    """Classification of duplicate intention."""

    ACCIDENTAL = "accidental"  # Unintended duplicates
    INTENTIONAL_BACKUP = "intentional_backup"  # Deliberate backups
    WORK_IN_PROGRESS = "work_in_progress"  # Version iterations
    SYSTEM_GENERATED = "system_generated"  # Thumbnails, cache
    SYNC_CONFLICT = "sync_conflict"  # Cloud sync conflicts
    ARCHIVE = "archive"  # Old versions kept for history
    UNKNOWN = "unknown"  # Cannot determine


@dataclass
class IntentClassification:
    """Classification result for duplicate group."""

    intent: DuplicateIntent
    confidence: float  # 0.0-1.0
    reasoning: List[str]  # Why this classification
    keep_recommendations: List[Path]  # Files to keep
    delete_recommendations: List[Path]  # Files safe to delete
    require_review: bool  # Human review needed
    evidence: Dict[str, any]  # Supporting evidence


@dataclass
class UserPreference:
    """Learned user preferences."""

    preferred_locations: Set[str]  # Directories user prefers
    ignored_patterns: Set[str]  # Patterns user wants to keep
    auto_delete_patterns: Set[str]  # Patterns user auto-deletes
    backup_indicators: Set[str]  # User-specific backup signs
    version_patterns: Set[str]  # User's versioning style


class IntentClassifier:
    """Classify why duplicates exist."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize intent classifier."""
        self.logger = logger or logging.getLogger(__name__)

        # Pattern databases
        self._init_patterns()

        # User preferences (learned over time)
        self.user_prefs = UserPreference(
            preferred_locations=set(),
            ignored_patterns=set(),
            auto_delete_patterns=set(),
            backup_indicators=set(),
            version_patterns=set(),
        )

    def _init_patterns(self):
        """Initialize detection patterns."""
        # Accidental indicators
        self.accidental_indicators = {
            "downloads",
            "temp",
            "tmp",
            "desktop",
            "untitled",
        }

        # Backup indicators
        self.backup_indicators = {
            "backup",
            "bak",
            "archive",
            "old",
            "save",
            "copy",
        }

        # Work-in-progress patterns
        self.wip_patterns = [
            r"_v\d+",  # _v1, _v2
            r"_draft",
            r"_final",
            r"_revised",
            r"\(draft\)",
            r"\(review\)",
        ]

        # System-generated indicators
        self.system_indicators = {
            "thumbnail",
            "cache",
            ".thumb",
            "._",  # macOS resource forks
            "thumbs.db",
            ".ds_store",
        }

        # Sync conflict patterns
        self.sync_patterns = [
            r"\(conflicted copy\)",
            r"\(1\)",
            r"\(2\)",
            r" - copy",
            r"dropbox.*conflict",
            r"onedrive.*conflict",
        ]

    def classify_group(
        self,
        duplicate_group: List[Path],
        timestamps: Optional[Dict[Path, float]] = None,
    ) -> IntentClassification:
        """
        Classify intent of duplicate group.

        Args:
            duplicate_group: List of duplicate files
            timestamps: Optional file timestamps

        Returns:
            Intent classification with recommendations
        """
        evidence = {}
        reasoning = []

        # Analyze file paths
        paths_lower = [str(p).lower() for p in duplicate_group]

        # Check for system-generated
        if self._is_system_generated(paths_lower):
            return self._create_classification(
                intent=DuplicateIntent.SYSTEM_GENERATED,
                confidence=0.95,
                reasoning=["Files match system-generated patterns"],
                group=duplicate_group,
                keep_indices=[0],  # Keep just one
                evidence={"type": "system"},
            )

        # Check for sync conflicts
        if self._is_sync_conflict(paths_lower):
            return self._create_classification(
                intent=DuplicateIntent.SYNC_CONFLICT,
                confidence=0.90,
                reasoning=["Files show cloud sync conflict patterns"],
                group=duplicate_group,
                keep_indices=self._find_newest(duplicate_group, timestamps),
                evidence={"type": "sync"},
            )

        # Check for work-in-progress
        if self._is_work_in_progress(paths_lower):
            return self._create_classification(
                intent=DuplicateIntent.WORK_IN_PROGRESS,
                confidence=0.85,
                reasoning=["Files show versioning patterns"],
                group=duplicate_group,
                keep_indices=self._find_latest_versions(duplicate_group, timestamps),
                evidence={"type": "wip"},
            )

        # Check for intentional backup
        if self._is_intentional_backup(duplicate_group, paths_lower):
            return self._create_classification(
                intent=DuplicateIntent.INTENTIONAL_BACKUP,
                confidence=0.80,
                reasoning=["Files located in backup directories"],
                group=duplicate_group,
                keep_indices=list(range(len(duplicate_group))),  # Keep all
                evidence={"type": "backup"},
            )

        # Check for accidental
        if self._is_accidental(duplicate_group, paths_lower):
            return self._create_classification(
                intent=DuplicateIntent.ACCIDENTAL,
                confidence=0.75,
                reasoning=["Files in temporary/download locations"],
                group=duplicate_group,
                keep_indices=self._find_best_location(duplicate_group),
                evidence={"type": "accidental"},
            )

        # Unknown - require review
        return self._create_classification(
            intent=DuplicateIntent.UNKNOWN,
            confidence=0.50,
            reasoning=["Cannot determine intent - manual review needed"],
            group=duplicate_group,
            keep_indices=[],
            evidence={"type": "unknown"},
            require_review=True,
        )

    def _is_system_generated(self, paths_lower: List[str]) -> bool:
        """Check if files are system-generated."""
        return any(
            any(ind in path for ind in self.system_indicators) for path in paths_lower
        )

    def _is_sync_conflict(self, paths_lower: List[str]) -> bool:
        """Check if files are sync conflicts."""
        return any(
            any(re.search(pattern, path) for pattern in self.sync_patterns)
            for path in paths_lower
        )

    def _is_work_in_progress(self, paths_lower: List[str]) -> bool:
        """Check if files are work-in-progress versions."""
        # Check for version patterns
        has_versions = any(
            any(re.search(pattern, path) for pattern in self.wip_patterns)
            for path in paths_lower
        )

        # Check for common WIP words
        wip_words = ["draft", "final", "revised", "updated", "edited"]
        has_wip_words = any(
            any(word in path for word in wip_words) for path in paths_lower
        )

        return has_versions or has_wip_words

    def _is_intentional_backup(self, group: List[Path], paths_lower: List[str]) -> bool:
        """Check if files are intentional backups."""
        # Check for backup indicators in path
        has_backup_indicator = any(
            any(ind in path for ind in self.backup_indicators) for path in paths_lower
        )

        # Check if files span different drives/locations
        parents = set(str(p.parent) for p in group)
        different_locations = len(parents) > 1

        # Backup locations
        backup_locations = {"backup", "external", "usb", "archive", "cloud"}
        in_backup_location = any(
            any(loc in str(p.parent).lower() for loc in backup_locations) for p in group
        )

        return has_backup_indicator or (different_locations and in_backup_location)

    def _is_accidental(self, group: List[Path], paths_lower: List[str]) -> bool:
        """Check if files are accidental duplicates."""
        # Check for accident-prone locations
        has_accidental_location = any(
            any(ind in path for ind in self.accidental_indicators)
            for path in paths_lower
        )

        # Check for identical names (no versioning)
        names = [p.name for p in group]
        identical_names = len(set(names)) < len(names)

        return has_accidental_location and identical_names

    def _find_newest(
        self, group: List[Path], timestamps: Optional[Dict[Path, float]]
    ) -> List[int]:
        """Find newest file(s)."""
        if not timestamps:
            return [0]

        max_time = max(
            (timestamps.get(p, 0) for p in group if p in timestamps), default=0
        )
        return [i for i, p in enumerate(group) if timestamps.get(p, 0) == max_time]

    def _find_latest_versions(
        self, group: List[Path], timestamps: Optional[Dict[Path, float]]
    ) -> List[int]:
        """Find latest version files."""
        # Look for version numbers
        version_regex = r"_v(\d+)|_(\d+)|\((\d+)\)"

        versions = []
        for i, path in enumerate(group):
            match = re.search(version_regex, path.name)
            if match:
                version_num = int(next(g for g in match.groups() if g))
                versions.append((i, version_num))

        if versions:
            max_version = max(v[1] for v in versions)
            return [i for i, v in versions if v == max_version]

        # Fallback to newest
        return self._find_newest(group, timestamps)

    def _find_best_location(self, group: List[Path]) -> List[int]:
        """Find file in best location."""
        # Priority order (higher = better)
        location_scores = {
            "documents": 10,
            "work": 9,
            "projects": 8,
            "pictures": 7,
            "videos": 6,
            "music": 5,
            "downloads": 2,
            "temp": 1,
            "tmp": 1,
            "desktop": 3,
        }

        scores = []
        for i, path in enumerate(group):
            path_lower = str(path.parent).lower()
            score = max(
                (v for k, v in location_scores.items() if k in path_lower), default=4
            )
            scores.append((i, score))

        max_score = max(s[1] for s in scores)
        return [i for i, s in scores if s == max_score]

    def _create_classification(
        self,
        intent: DuplicateIntent,
        confidence: float,
        reasoning: List[str],
        group: List[Path],
        keep_indices: List[int],
        evidence: Dict,
        require_review: bool = False,
    ) -> IntentClassification:
        """Create classification result."""
        keep_files = [group[i] for i in keep_indices] if keep_indices else []
        delete_files = [f for i, f in enumerate(group) if i not in keep_indices]

        return IntentClassification(
            intent=intent,
            confidence=confidence,
            reasoning=reasoning,
            keep_recommendations=keep_files,
            delete_recommendations=delete_files,
            require_review=require_review or intent == DuplicateIntent.UNKNOWN,
            evidence=evidence,
        )

    def learn_from_decision(
        self,
        classification: IntentClassification,
        user_kept: List[Path],
        user_deleted: List[Path],
    ):
        """
        Learn from user's decision.

        Args:
            classification: Original classification
            user_kept: Files user chose to keep
            user_deleted: Files user chose to delete
        """
        # Learn preferred locations
        for path in user_kept:
            self.user_prefs.preferred_locations.add(str(path.parent))

        # Learn patterns
        if classification.intent == DuplicateIntent.INTENTIONAL_BACKUP:
            # User confirmed it's a backup
            for path in user_kept:
                if "backup" in str(path).lower():
                    self.user_prefs.backup_indicators.add("backup")

        # Learn version patterns
        if classification.intent == DuplicateIntent.WORK_IN_PROGRESS:
            for path in user_kept:
                match = re.search(r"(_v\d+|_\d+|\(\d+\))", path.name)
                if match:
                    self.user_prefs.version_patterns.add(match.group(1))

        self.logger.debug(
            f"Learned from user decision for {classification.intent.value}"
        )

    def get_statistics(self, classifications: List[IntentClassification]) -> Dict:
        """Get classification statistics."""
        intent_counts = {}
        for intent in DuplicateIntent:
            intent_counts[intent.value] = sum(
                1 for c in classifications if c.intent == intent
            )

        avg_confidence = (
            sum(c.confidence for c in classifications) / len(classifications)
            if classifications
            else 0
        )

        review_needed = sum(1 for c in classifications if c.require_review)

        return {
            "intent_distribution": intent_counts,
            "average_confidence": avg_confidence,
            "review_needed": review_needed,
            "total_classified": len(classifications),
        }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    print("=" * 70)
    print("Duplicate Intent Classification Engine")
    print("=" * 70)

    # Demo with mock data
    classifier = IntentClassifier()

    # Test cases
    test_cases = [
        # Accidental duplicates
        (
            [
                Path("/home/user/Downloads/report.pdf"),
                Path("/home/user/Downloads/report (1).pdf"),
                Path("/home/user/Desktop/report.pdf"),
            ],
            "Accidental Downloads",
        ),
        # Work in progress
        (
            [
                Path("/home/user/Documents/thesis_v1.docx"),
                Path("/home/user/Documents/thesis_v2.docx"),
                Path("/home/user/Documents/thesis_final.docx"),
            ],
            "Work in Progress",
        ),
        # Intentional backup
        (
            [
                Path("/home/user/Documents/important.xlsx"),
                Path("/media/backup/Documents/important.xlsx"),
                Path("/mnt/usb/backup/important.xlsx"),
            ],
            "Intentional Backup",
        ),
        # Sync conflict
        (
            [
                Path("/home/user/Dropbox/notes.txt"),
                Path("/home/user/Dropbox/notes (conflicted copy).txt"),
            ],
            "Sync Conflict",
        ),
        # System generated
        (
            [
                Path("/home/user/Pictures/photo.jpg"),
                Path("/home/user/Pictures/.thumbnails/photo.jpg"),
                Path("/home/user/Pictures/._photo.jpg"),
            ],
            "System Generated",
        ),
    ]

    print("\n🧪 Testing Classifications:\n")

    for i, (group, description) in enumerate(test_cases, 1):
        print(f"Test Case {i}: {description}")
        print(f"Files: {[p.name for p in group]}")

        classification = classifier.classify_group(group)

        print(f"  ✓ Intent: {classification.intent.value}")
        print(f"  ✓ Confidence: {classification.confidence:.0%}")
        print(f"  ✓ Reasoning: {', '.join(classification.reasoning)}")
        print(f"  ✓ Keep: {[p.name for p in classification.keep_recommendations]}")
        print(f"  ✓ Delete: {[p.name for p in classification.delete_recommendations]}")
        print(f"  ✓ Review needed: {classification.require_review}")
        print()

    print("✨ Features:")
    print("  • Understands duplicate intent")
    print("  • Context-aware recommendations")
    print("  • Respects user workflow")
    print("  • Learns from decisions")
    print("  • Reduces manual review")

    print("=" * 70)
