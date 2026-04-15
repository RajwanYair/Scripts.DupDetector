"""
ML Foundation Module
Sprint 2 Phase 1: Machine Learning Framework Integration

Provides core machine learning infrastructure for:
- Content classification
- Model training and evaluation
- Feature extraction
- ML pipeline management

Author: Duplicate Detector Team
Version: 3.2.0 (Sprint 2)
Framework: Universal Enhancement Framework v11.0.0
"""

import hashlib
import json
import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import numpy as np

    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    logging.warning("NumPy not available - some ML features will be limited")

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import (
        accuracy_score,
        confusion_matrix,
        f1_score,
        precision_score,
        recall_score,
    )
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler

    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn not available - ML training features disabled")


class ContentType(Enum):
    """File content types for classification."""

    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    ARCHIVE = "archive"
    EXECUTABLE = "executable"
    DOCUMENT = "document"
    CODE = "code"
    UNKNOWN = "unknown"


@dataclass
class ClassificationResult:
    """Result of content classification."""

    content_type: ContentType
    confidence: float
    mime_type: Optional[str] = None
    features: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "content_type": self.content_type.value,
            "confidence": self.confidence,
            "mime_type": self.mime_type,
            "features": self.features,
        }


@dataclass
class MLMetrics:
    """ML model evaluation metrics."""

    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: Optional[List[List[int]]] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "accuracy": self.accuracy,
            "precision": self.precision,
            "recall": self.recall,
            "f1_score": self.f1_score,
            "confusion_matrix": self.confusion_matrix,
        }

    def __str__(self) -> str:
        """String representation."""
        return (
            f"Accuracy: {self.accuracy:.2%}, "
            f"Precision: {self.precision:.2%}, "
            f"Recall: {self.recall:.2%}, "
            f"F1: {self.f1_score:.2%}"
        )


class FeatureExtractor:
    """Extract features from files for ML classification."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize feature extractor."""
        self.logger = logger or logging.getLogger(__name__)

    def extract_features(self, file_path: Path) -> Dict[str, Any]:
        """
        Extract features from a file.

        Args:
            file_path: Path to file

        Returns:
            Dictionary of features
        """
        features = {}

        try:
            stat = file_path.stat()

            # Basic features
            features["size"] = stat.st_size
            features["extension"] = file_path.suffix.lower()

            # Read first bytes for magic number detection
            with open(file_path, "rb") as f:
                header = f.read(512)
                features["header_hash"] = hashlib.md5(header).hexdigest()
                features["has_null_bytes"] = b"\x00" in header
                features["ascii_ratio"] = (
                    sum(1 for b in header if 32 <= b < 127) / len(header)
                    if header
                    else 0
                )

            # Extension-based hints
            text_extensions = {
                ".txt",
                ".md",
                ".log",
                ".csv",
                ".json",
                ".xml",
                ".html",
                ".css",
                ".js",
            }
            image_extensions = {
                ".jpg",
                ".jpeg",
                ".png",
                ".gif",
                ".bmp",
                ".svg",
                ".webp",
            }
            video_extensions = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"}
            audio_extensions = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac"}
            archive_extensions = {".zip", ".tar", ".gz", ".7z", ".rar", ".bz2"}
            code_extensions = {
                ".py",
                ".java",
                ".cpp",
                ".c",
                ".h",
                ".js",
                ".ts",
                ".go",
                ".rs",
            }

            ext = features["extension"]
            features["is_text_ext"] = ext in text_extensions
            features["is_image_ext"] = ext in image_extensions
            features["is_video_ext"] = ext in video_extensions
            features["is_audio_ext"] = ext in audio_extensions
            features["is_archive_ext"] = ext in archive_extensions
            features["is_code_ext"] = ext in code_extensions

            return features

        except Exception as e:
            self.logger.error(f"Error extracting features from {file_path}: {e}")
            return {"error": str(e)}


class MLPipeline:
    """Machine learning training and evaluation pipeline."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize ML pipeline."""
        self.logger = logger or logging.getLogger(__name__)
        self.model = None
        self.scaler = None
        self.feature_extractor = FeatureExtractor(logger)

        if not SKLEARN_AVAILABLE:
            self.logger.warning("scikit-learn not available - ML pipeline disabled")

    def train(self, X_train, y_train, model_type: str = "random_forest") -> bool:
        """
        Train a classification model.

        Args:
            X_train: Training features
            y_train: Training labels
            model_type: Type of model to train

        Returns:
            True if training succeeded
        """
        if not SKLEARN_AVAILABLE:
            self.logger.error("scikit-learn not available")
            return False

        try:
            self.logger.info(f"Training {model_type} model with {len(X_train)} samples")

            # Scale features
            self.scaler = StandardScaler()
            X_train_scaled = self.scaler.fit_transform(X_train)

            # Train model
            if model_type == "random_forest":
                self.model = RandomForestClassifier(
                    n_estimators=100, max_depth=20, random_state=42, n_jobs=-1
                )
            else:
                raise ValueError(f"Unknown model type: {model_type}")

            self.model.fit(X_train_scaled, y_train)

            self.logger.info("Model training completed")
            return True

        except Exception as e:
            self.logger.error(f"Error training model: {e}")
            return False

    def evaluate(self, X_test, y_test) -> Optional[MLMetrics]:
        """
        Evaluate model on test data.

        Args:
            X_test: Test features
            y_test: Test labels

        Returns:
            MLMetrics object or None if evaluation failed
        """
        if not SKLEARN_AVAILABLE or self.model is None:
            self.logger.error("Model not trained or scikit-learn not available")
            return None

        try:
            # Scale test features
            X_test_scaled = self.scaler.transform(X_test)

            # Make predictions
            y_pred = self.model.predict(X_test_scaled)

            # Calculate metrics
            metrics = MLMetrics(
                accuracy=accuracy_score(y_test, y_pred),
                precision=precision_score(
                    y_test, y_pred, average="weighted", zero_division=0
                ),
                recall=recall_score(
                    y_test, y_pred, average="weighted", zero_division=0
                ),
                f1_score=f1_score(y_test, y_pred, average="weighted", zero_division=0),
                confusion_matrix=confusion_matrix(y_test, y_pred).tolist(),
            )

            self.logger.info(f"Model evaluation: {metrics}")
            return metrics

        except Exception as e:
            self.logger.error(f"Error evaluating model: {e}")
            return None

    def predict(self, X) -> Optional[np.ndarray]:
        """
        Make predictions on new data.

        Args:
            X: Features to predict

        Returns:
            Predictions array or None if prediction failed
        """
        if not SKLEARN_AVAILABLE or self.model is None:
            self.logger.error("Model not trained or scikit-learn not available")
            return None

        try:
            X_scaled = self.scaler.transform(X)
            return self.model.predict(X_scaled)
        except Exception as e:
            self.logger.error(f"Error making predictions: {e}")
            return None

    def save_model(self, path: Path) -> bool:
        """
        Save trained model to disk.

        Args:
            path: Path to save model

        Returns:
            True if save succeeded
        """
        if self.model is None:
            self.logger.error("No model to save")
            return False

        try:
            import joblib

            path.parent.mkdir(parents=True, exist_ok=True)

            model_data = {"model": self.model, "scaler": self.scaler}
            joblib.dump(model_data, path)

            self.logger.info(f"Model saved to {path}")
            return True

        except Exception as e:
            self.logger.error(f"Error saving model: {e}")
            return False

    def load_model(self, path: Path) -> bool:
        """
        Load trained model from disk.

        Args:
            path: Path to load model from

        Returns:
            True if load succeeded
        """
        try:
            import joblib

            model_data = joblib.load(path)

            self.model = model_data["model"]
            self.scaler = model_data["scaler"]

            self.logger.info(f"Model loaded from {path}")
            return True

        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            return False


class MLManager:
    """High-level ML management interface."""

    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize ML manager."""
        self.logger = logger or logging.getLogger(__name__)
        self.pipeline = MLPipeline(logger)
        self.logger.info("ML Foundation initialized")

        # Report available features
        if SKLEARN_AVAILABLE:
            self.logger.info("✅ scikit-learn available - ML training enabled")
        else:
            self.logger.warning(
                "⚠️  scikit-learn not available - install with: pip install scikit-learn"
            )

        if NUMPY_AVAILABLE:
            self.logger.info("✅ NumPy available")
        else:
            self.logger.warning(
                "⚠️  NumPy not available - install with: pip install numpy"
            )

    def get_capabilities(self) -> Dict[str, bool]:
        """Get available ML capabilities."""
        return {
            "sklearn": SKLEARN_AVAILABLE,
            "numpy": NUMPY_AVAILABLE,
            "training": SKLEARN_AVAILABLE,
            "prediction": SKLEARN_AVAILABLE and self.pipeline.model is not None,
        }


if __name__ == "__main__":
    # Demo usage
    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("ML Foundation Module - Sprint 2 Phase 1")
    print("=" * 60)

    manager = MLManager()
    capabilities = manager.get_capabilities()

    print("\n📊 ML Capabilities:")
    for feature, available in capabilities.items():
        status = "✅" if available else "❌"
        print(f"  {status} {feature}")

    print("\n✨ Features:")
    print("  • Content classification")
    print("  • Feature extraction")
    print("  • Model training pipeline")
    print("  • Performance metrics")

    print("\n🎯 Next Steps:")
    print("  1. Implement content_classifier.py")
    print("  2. Add semantic similarity detection")
    print("  3. Build intelligent recommendations")
    print("=" * 60)
