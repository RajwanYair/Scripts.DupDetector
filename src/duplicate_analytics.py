"""
Duplicate Pattern Mining & Analytics Engine
Revolutionary analytics system for understanding duplication behavior

Features:
- Pattern discovery (when, where, why duplicates occur)
- Predictive growth modeling
- User behavior profiling
- Cost analysis
- Anomaly detection
- Actionable insights

Author: Duplicate Detector Team
Version: 3.3.0
"""

import logging
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import numpy as np


@dataclass
class DuplicatePattern:
    """Discovered duplicate pattern."""

    pattern_type: str  # temporal, spatial, behavioral, anomaly
    description: str
    confidence: float  # 0.0-1.0
    frequency: int
    impact_gb: float
    recommendation: str
    evidence: List[str] = field(default_factory=list)


@dataclass
class UserProfile:
    """User duplication behavior profile."""

    profile_type: str  # hoarder, organizer, chaotic, systematic
    total_duplicates: int
    total_waste_gb: float
    avg_duplicates_per_week: float
    peak_duplication_hours: List[int]
    top_duplicate_sources: List[str]
    duplication_trend: str  # increasing, decreasing, stable
    risk_score: float  # 0.0-1.0


@dataclass
class DuplicateAnalytics:
    """Comprehensive duplicate analytics."""

    total_files_scanned: int
    total_duplicates: int
    total_duplicate_groups: int
    total_waste_gb: float
    avg_duplicate_size_mb: float
    largest_duplicate_gb: float
    patterns: List[DuplicatePattern]
    user_profile: UserProfile
    predictions: Dict[str, any]
    cost_analysis: Dict[str, float]
    anomalies: List[str]
    recommendations: List[str]


class PatternMiner:
    """Mine patterns from duplicate data."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize pattern miner."""
        self.logger = logger or logging.getLogger(__name__)

    def mine_patterns(
        self, duplicate_groups: List[List[Path]], timestamps: Dict[Path, float]
    ) -> List[DuplicatePattern]:
        """
        Discover patterns in duplicate data.

        Args:
            duplicate_groups: List of duplicate file groups
            timestamps: File creation/modification timestamps

        Returns:
            List of discovered patterns
        """
        patterns = []

        # Temporal patterns
        patterns.extend(self._find_temporal_patterns(duplicate_groups, timestamps))

        # Spatial patterns
        patterns.extend(self._find_spatial_patterns(duplicate_groups))

        # Size patterns
        patterns.extend(self._find_size_patterns(duplicate_groups))

        # Naming patterns
        patterns.extend(self._find_naming_patterns(duplicate_groups))

        self.logger.info(f"Discovered {len(patterns)} duplication patterns")

        return patterns

    def _find_temporal_patterns(
        self, groups: List[List[Path]], timestamps: Dict[Path, float]
    ) -> List[DuplicatePattern]:
        """Find time-based patterns."""
        patterns = []

        # Extract hours from timestamps
        hours = []
        for group in groups:
            for file_path in group:
                if file_path in timestamps:
                    dt = datetime.fromtimestamp(timestamps[file_path])
                    hours.append(dt.hour)

        if not hours:
            return patterns

        # Find peak hours
        hour_counts = Counter(hours)
        peak_hour = hour_counts.most_common(1)[0][0]
        peak_count = hour_counts[peak_hour]

        if peak_count > len(hours) * 0.2:  # >20% in single hour
            patterns.append(
                DuplicatePattern(
                    pattern_type="temporal",
                    description=f"Peak duplication at {peak_hour}:00-{peak_hour+1}:00",
                    confidence=0.85,
                    frequency=peak_count,
                    impact_gb=0.0,
                    recommendation=f"Schedule auto-cleanup after {peak_hour+2}:00",
                    evidence=[f"{peak_count} duplicates created during this hour"],
                )
            )

        # Weekday vs weekend
        weekdays = []
        for group in groups:
            for file_path in group:
                if file_path in timestamps:
                    dt = datetime.fromtimestamp(timestamps[file_path])
                    weekdays.append(dt.weekday())

        weekend_pct = sum(1 for d in weekdays if d >= 5) / len(weekdays) if weekdays else 0
        if weekend_pct > 0.6:
            patterns.append(
                DuplicatePattern(
                    pattern_type="temporal",
                    description="Most duplicates created on weekends",
                    confidence=0.80,
                    frequency=int(len(weekdays) * weekend_pct),
                    impact_gb=0.0,
                    recommendation="Run weekend cleanup automation",
                    evidence=[f"{weekend_pct*100:.0f}% of duplicates on weekends"],
                )
            )

        return patterns

    def _find_spatial_patterns(self, groups: List[List[Path]]) -> List[DuplicatePattern]:
        """Find location-based patterns."""
        patterns = []

        # Count duplicates by directory
        dir_counts = defaultdict(int)
        for group in groups:
            dirs = set(str(f.parent) for f in group)
            for d in dirs:
                dir_counts[d] += 1

        if not dir_counts:
            return patterns

        # Find hotspot directories
        top_dir, top_count = max(dir_counts.items(), key=lambda x: x[1])
        total = sum(dir_counts.values())

        if top_count > total * 0.3:  # >30% in one directory
            patterns.append(
                DuplicatePattern(
                    pattern_type="spatial",
                    description=f"Duplication hotspot: {Path(top_dir).name}",
                    confidence=0.90,
                    frequency=top_count,
                    impact_gb=0.0,
                    recommendation=f"Review organization in {Path(top_dir).name}",
                    evidence=[f"{top_count}/{total} duplicates in this location"],
                )
            )

        # Cross-drive duplication
        drives = set(str(Path(d).anchor) for d in dir_counts.keys())
        if len(drives) > 1:
            patterns.append(
                DuplicatePattern(
                    pattern_type="spatial",
                    description=f"Duplicates across {len(drives)} drives/locations",
                    confidence=0.85,
                    frequency=len(groups),
                    impact_gb=0.0,
                    recommendation="Consider centralized storage strategy",
                    evidence=[f"Files scattered across: {', '.join(drives)}"],
                )
            )

        return patterns

    def _find_size_patterns(self, groups: List[List[Path]]) -> List[DuplicatePattern]:
        """Find size-based patterns."""
        patterns = []

        # Analyze file sizes
        sizes = []
        for group in groups:
            for file_path in group:
                try:
                    sizes.append(file_path.stat().st_size)
                except OSError:
                    pass

        if not sizes:
            return patterns

        # Large file duplication
        large_files = [s for s in sizes if s > 100 * 1024 * 1024]  # >100MB
        if large_files and len(large_files) > len(sizes) * 0.1:
            patterns.append(
                DuplicatePattern(
                    pattern_type="behavioral",
                    description=f"Frequently duplicating large files (>100MB)",
                    confidence=0.80,
                    frequency=len(large_files),
                    impact_gb=sum(large_files) / (1024**3),
                    recommendation="Use links or cloud sync for large files",
                    evidence=[
                        f"{len(large_files)} large files taking {sum(large_files)/(1024**3):.1f}GB"
                    ],
                )
            )

        return patterns

    def _find_naming_patterns(self, groups: List[List[Path]]) -> List[DuplicatePattern]:
        """Find naming-based patterns."""
        patterns = []

        # Check for version suffixes
        version_indicators = [" (1)", " (2)", "_v1", "_v2", "_copy", " copy"]
        version_count = 0

        for group in groups:
            for file_path in group:
                name = file_path.name.lower()
                if any(ind in name for ind in version_indicators):
                    version_count += 1
                    break

        if version_count > len(groups) * 0.2:
            patterns.append(
                DuplicatePattern(
                    pattern_type="behavioral",
                    description="Creating multiple file versions manually",
                    confidence=0.90,
                    frequency=version_count,
                    impact_gb=0.0,
                    recommendation="Use version control (Git) or file history",
                    evidence=[f"{version_count} files with version indicators"],
                )
            )

        return patterns


class UserProfiler:
    """Profile user duplication behavior."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize user profiler."""
        self.logger = logger or logging.getLogger(__name__)

    def profile_user(
        self,
        duplicate_groups: List[List[Path]],
        total_waste_gb: float,
        timestamps: Dict[Path, float],
        patterns: List[DuplicatePattern],
    ) -> UserProfile:
        """
        Create user behavior profile.

        Args:
            duplicate_groups: Duplicate file groups
            total_waste_gb: Total wasted space
            timestamps: File timestamps
            patterns: Discovered patterns

        Returns:
            User behavior profile
        """
        # Calculate metrics
        total_duplicates = sum(len(group) for group in duplicate_groups)

        # Estimate weekly rate (assume data from last 30 days)
        avg_per_week = total_duplicates / 4.0

        # Find peak hours
        hours = []
        for group in duplicate_groups:
            for file_path in group:
                if file_path in timestamps:
                    dt = datetime.fromtimestamp(timestamps[file_path])
                    hours.append(dt.hour)

        peak_hours = [h for h, count in Counter(hours).most_common(3)]

        # Top sources (directories)
        sources = Counter()
        for group in duplicate_groups:
            for file_path in group:
                sources[str(file_path.parent)] += 1

        top_sources = [src for src, _ in sources.most_common(3)]

        # Determine trend (mock for now)
        trend = "stable"

        # Calculate risk score
        risk_score = min(1.0, (total_waste_gb / 100) + (avg_per_week / 100))

        # Classify user type
        profile_type = self._classify_user_type(total_duplicates, total_waste_gb, patterns)

        profile = UserProfile(
            profile_type=profile_type,
            total_duplicates=total_duplicates,
            total_waste_gb=total_waste_gb,
            avg_duplicates_per_week=avg_per_week,
            peak_duplication_hours=peak_hours,
            top_duplicate_sources=[Path(s).name for s in top_sources],
            duplication_trend=trend,
            risk_score=risk_score,
        )

        self.logger.info(f"User profile: {profile_type}, risk: {risk_score:.2f}")

        return profile

    def _classify_user_type(
        self, total_duplicates: int, waste_gb: float, patterns: List[DuplicatePattern]
    ) -> str:
        """Classify user duplication behavior type."""
        # Hoarder: many duplicates, high waste, no clear pattern
        if total_duplicates > 1000 and waste_gb > 50:
            return "hoarder"

        # Chaotic: duplicates everywhere, scattered patterns
        spatial_patterns = [p for p in patterns if p.pattern_type == "spatial"]
        if len(spatial_patterns) > 2:
            return "chaotic"

        # Systematic: clear patterns, predictable behavior
        if len(patterns) > 3 and all(p.confidence > 0.8 for p in patterns):
            return "systematic"

        # Organizer: low duplicates, controlled waste
        if total_duplicates < 100 and waste_gb < 5:
            return "organizer"

        return "moderate"


class AnalyticsEngine:
    """Comprehensive duplicate analytics engine."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize analytics engine."""
        self.logger = logger or logging.getLogger(__name__)
        self.pattern_miner = PatternMiner(logger)
        self.user_profiler = UserProfiler(logger)

    def analyze(
        self,
        total_files: int,
        duplicate_groups: List[List[Path]],
        timestamps: Optional[Dict[Path, float]] = None,
    ) -> DuplicateAnalytics:
        """
        Perform comprehensive duplicate analytics.

        Args:
            total_files: Total files scanned
            duplicate_groups: Duplicate file groups
            timestamps: Optional file timestamps

        Returns:
            Comprehensive analytics
        """
        self.logger.info("Performing duplicate analytics...")

        # Use current time if no timestamps
        if timestamps is None:
            timestamps = {}

        # Basic statistics
        total_duplicates = sum(len(group) for group in duplicate_groups)
        total_groups = len(duplicate_groups)

        # Calculate waste
        total_waste_bytes = 0
        sizes = []

        for group in duplicate_groups:
            group_size = 0
            for file_path in group:
                try:
                    size = file_path.stat().st_size
                    group_size = max(group_size, size)
                    sizes.append(size)
                except OSError:
                    pass

            # Waste is all but one copy
            total_waste_bytes += group_size * (len(group) - 1)

        total_waste_gb = total_waste_bytes / (1024**3)
        avg_size_mb = (sum(sizes) / len(sizes) / (1024**2)) if sizes else 0
        largest_gb = (max(sizes) / (1024**3)) if sizes else 0

        # Mine patterns
        patterns = self.pattern_miner.mine_patterns(duplicate_groups, timestamps)

        # Profile user
        user_profile = self.user_profiler.profile_user(
            duplicate_groups, total_waste_gb, timestamps, patterns
        )

        # Predictions
        predictions = self._generate_predictions(user_profile, total_waste_gb, patterns)

        # Cost analysis
        cost_analysis = self._calculate_costs(total_waste_gb)

        # Anomalies
        anomalies = self._detect_anomalies(duplicate_groups, patterns)

        # Recommendations
        recommendations = self._generate_recommendations(user_profile, patterns, anomalies)

        analytics = DuplicateAnalytics(
            total_files_scanned=total_files,
            total_duplicates=total_duplicates,
            total_duplicate_groups=total_groups,
            total_waste_gb=total_waste_gb,
            avg_duplicate_size_mb=avg_size_mb,
            largest_duplicate_gb=largest_gb,
            patterns=patterns,
            user_profile=user_profile,
            predictions=predictions,
            cost_analysis=cost_analysis,
            anomalies=anomalies,
            recommendations=recommendations,
        )

        self.logger.info(f"Analytics complete: {len(patterns)} patterns found")

        return analytics

    def _generate_predictions(
        self,
        profile: UserProfile,
        current_waste_gb: float,
        patterns: List[DuplicatePattern],
    ) -> Dict[str, any]:
        """Generate predictive insights."""
        # Predict future growth
        weekly_growth_gb = profile.avg_duplicates_per_week * 0.01  # Rough estimate

        predictions = {
            "waste_in_30_days": current_waste_gb + (weekly_growth_gb * 4),
            "waste_in_90_days": current_waste_gb + (weekly_growth_gb * 12),
            "waste_in_365_days": current_waste_gb + (weekly_growth_gb * 52),
            "time_to_100gb": (
                (100 - current_waste_gb) / weekly_growth_gb
                if weekly_growth_gb > 0
                else float("inf")
            ),
            "projected_trend": "increasing" if weekly_growth_gb > 0.1 else "stable",
        }

        return predictions

    def _calculate_costs(self, waste_gb: float) -> Dict[str, float]:
        """Calculate financial cost of duplicates."""
        # Cost estimates
        cloud_cost_per_gb_per_month = 0.023  # AWS S3 standard
        ssd_cost_per_gb = 0.10  # Local SSD cost
        hdd_cost_per_gb = 0.02  # Local HDD cost

        costs = {
            "cloud_storage_monthly": waste_gb * cloud_cost_per_gb_per_month,
            "cloud_storage_yearly": waste_gb * cloud_cost_per_gb_per_month * 12,
            "ssd_hardware_cost": waste_gb * ssd_cost_per_gb,
            "hdd_hardware_cost": waste_gb * hdd_cost_per_gb,
            "potential_savings": waste_gb * cloud_cost_per_gb_per_month * 12,
        }

        return costs

    def _detect_anomalies(
        self, groups: List[List[Path]], patterns: List[DuplicatePattern]
    ) -> List[str]:
        """Detect anomalous duplication behavior."""
        anomalies = []

        # Sudden spike
        if len(groups) > 1000:
            anomalies.append(
                f"⚠️ Unusually high duplicate count ({len(groups)} groups). "
                "Possible accidental mass copy or ransomware activity."
            )

        # All recent
        # (would need timestamps to implement properly)

        # Suspicious patterns
        for pattern in patterns:
            if pattern.confidence > 0.9 and pattern.frequency > 500:
                anomalies.append(f"⚠️ Strong duplication pattern detected: {pattern.description}")

        return anomalies

    def _generate_recommendations(
        self,
        profile: UserProfile,
        patterns: List[DuplicatePattern],
        anomalies: List[str],
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        # Profile-based recommendations
        if profile.profile_type == "hoarder":
            recommendations.append("💡 Enable auto-cleanup policies to maintain organization")
            recommendations.append("💡 Schedule weekly deduplication scans")

        elif profile.profile_type == "chaotic":
            recommendations.append("💡 Implement folder structure best practices")
            recommendations.append("💡 Use centralized storage location")

        elif profile.profile_type == "systematic":
            recommendations.append("💡 Your duplication is predictable - set up automation")

        # Pattern-based recommendations
        for pattern in patterns:
            if pattern.recommendation:
                recommendations.append(f"💡 {pattern.recommendation}")

        # Risk-based recommendations
        if profile.risk_score > 0.7:
            recommendations.append(
                f"⚠️ High duplication risk (score: {profile.risk_score:.2f}). "
                "Take immediate action."
            )

        # Cost-based recommendations
        if profile.total_waste_gb > 50:
            recommendations.append(
                f"💰 Cleaning {profile.total_waste_gb:.1f}GB could save "
                f"${profile.total_waste_gb * 0.023 * 12:.2f}/year in cloud costs"
            )

        return recommendations


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    print("=" * 70)
    print("Duplicate Pattern Mining & Analytics Engine")
    print("=" * 70)

    # Mock data for demonstration
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)

        # Create mock duplicate groups
        groups = []
        for i in range(50):
            group = [
                base / f"file_{i}_copy1.txt",
                base / f"file_{i}_copy2.txt",
                base / f"Downloads/file_{i}.txt",
            ]
            # Create files
            for f in group:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(f"content {i}")
            groups.append(group)

        # Mock timestamps
        timestamps = {}
        for group in groups:
            for f in group:
                timestamps[f] = datetime.now().timestamp()

        # Run analytics
        engine = AnalyticsEngine()
        analytics = engine.analyze(1000, groups, timestamps)

        print("\n📊 Analytics Summary:")
        print(f"  Total files scanned: {analytics.total_files_scanned}")
        print(f"  Duplicates found: {analytics.total_duplicates}")
        print(f"  Duplicate groups: {analytics.total_duplicate_groups}")
        print(f"  Wasted space: {analytics.total_waste_gb:.2f} GB")

        print("\n👤 User Profile:")
        print(f"  Type: {analytics.user_profile.profile_type}")
        print(f"  Risk score: {analytics.user_profile.risk_score:.2f}")
        print(f"  Trend: {analytics.user_profile.duplication_trend}")

        print("\n🔍 Discovered Patterns:")
        for i, pattern in enumerate(analytics.patterns[:5], 1):
            print(f"  {i}. {pattern.description}")
            print(f"     Confidence: {pattern.confidence:.0%}")
            print(f"     Recommendation: {pattern.recommendation}")

        print("\n🔮 Predictions:")
        for key, value in analytics.predictions.items():
            if isinstance(value, float) and value < 1000:
                print(f"  {key}: {value:.1f} GB")
            else:
                print(f"  {key}: {value}")

        print("\n💰 Cost Analysis:")
        for key, value in analytics.cost_analysis.items():
            print(f"  {key}: ${value:.2f}")

        print("\n💡 Recommendations:")
        for rec in analytics.recommendations[:5]:
            print(f"  {rec}")

        print("\n✨ Features:")
        print("  • Pattern discovery")
        print("  • User profiling")
        print("  • Predictive analytics")
        print("  • Cost analysis")
        print("  • Actionable insights")

        print("=" * 70)
