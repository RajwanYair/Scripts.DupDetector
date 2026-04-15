# ML Features API Documentation

**Sprint 2: AI/ML Intelligence Layer**  
**Version:** 3.2.0  
**Last Updated:** February 5, 2026

---

## Overview

The ML Features module provides intelligent content analysis, semantic similarity detection, and automated recommendations for duplicate file management.

### Modules

1. **ml_foundation** - Core ML infrastructure
2. **content_classifier** - Intelligent file classification
3. **semantic_similarity** - Near-duplicate detection
4. **ml_recommender** - Smart file selection and recommendations

---

## ml_foundation

Core machine learning infrastructure and pipeline management.

### Classes

#### `MLPipeline`

Training and evaluation pipeline for ML models.

```python
from ml_foundation import MLPipeline

pipeline = MLPipeline()

# Train a model
X_train, y_train = load_training_data()
pipeline.train(X_train, y_train, model_type="random_forest")

# Evaluate on test set
X_test, y_test = load_test_data()
metrics = pipeline.evaluate(X_test, y_test)
print(f"Accuracy: {metrics.accuracy:.2%}")

# Save trained model
pipeline.save_model(Path("models/classifier.pkl"))

# Load model later
pipeline.load_model(Path("models/classifier.pkl"))
```

#### `FeatureExtractor`

Extract features from files for ML classification.

```python
from ml_foundation import FeatureExtractor

extractor = FeatureExtractor()

# Extract features from a file
features = extractor.extract_features(Path("document.pdf"))

# Features include:
# - size: File size in bytes
# - extension: File extension
# - header_hash: MD5 of first 512 bytes
# - has_null_bytes: Binary file indicator
# - ascii_ratio: Text content ratio
# - is_*_ext: Extension category flags
```

#### `MLManager`

High-level ML management interface.

```python
from ml_foundation import MLManager

manager = MLManager()

# Check available capabilities
capabilities = manager.get_capabilities()
if capabilities["sklearn"]:
    print("scikit-learn available - ML training enabled")
if capabilities["prediction"]:
    print("Trained model available - predictions enabled")
```

### Data Classes

#### `ContentType` (Enum)

```python
class ContentType(Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    ARCHIVE = "archive"
    EXECUTABLE = "executable"
    DOCUMENT = "document"
    CODE = "code"
    UNKNOWN = "unknown"
```

#### `MLMetrics`

```python
@dataclass
class MLMetrics:
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: Optional[List[List[int]]]
```

---

## content_classifier

Intelligent file content classification system.

### Classes

#### `ContentClassifier`

Multi-phase content classification with weighted confidence scoring.

```python
from content_classifier import ContentClassifier

classifier = ContentClassifier()

# Classify a single file
result = classifier.classify(Path("document.pdf"))
print(f"Type: {result.content_type.value}")
print(f"Confidence: {result.confidence:.1%}")
print(f"MIME: {result.mime_type}")

# Classify multiple files
files = [Path("file1.jpg"), Path("file2.txt"), Path("file3.mp4")]
results = classifier.classify_batch(files)

# Get statistics
stats = classifier.get_statistics(results)
for content_type, count in stats.items():
    print(f"{content_type}: {count} files")
```

### Classification Phases

The classifier uses a multi-phase approach for highest accuracy:

1. **Magic Numbers** (95% confidence) - File signature detection
2. **python-magic** (90% confidence) - MIME type detection
3. **MIME Type Guessing** (70% confidence) - Standard library
4. **Extension Mapping** (60% confidence) - File extension
5. **Content Analysis** (50% confidence) - Heuristic analysis

Results are combined using weighted voting.

### Data Classes

#### `ClassificationResult`

```python
@dataclass
class ClassificationResult:
    content_type: ContentType
    confidence: float
    mime_type: Optional[str]
    features: Optional[Dict[str, Any]]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
```

### Supported Content Types

- **Text**: txt, md, log, csv, json, xml, yaml, ini, conf
- **Code**: py, java, cpp, c, h, js, ts, go, rs, rb, php, swift
- **Images**: jpg, jpeg, png, gif, bmp, svg, webp, ico, tiff
- **Documents**: pdf, doc, docx, xls, xlsx, ppt, pptx, odt, ods
- **Video**: mp4, avi, mkv, mov, wmv, flv, webm, m4v
- **Audio**: mp3, wav, flac, ogg, m4a, aac, wma
- **Archives**: zip, tar, gz, bz2, 7z, rar, xz
- **Executables**: exe, dll, so, dylib, bin, app

---

## semantic_similarity

Semantic similarity detection for near-duplicates.

### Classes

#### `PerceptualImageHasher`

Perceptual hashing for visual similarity.

```python
from semantic_similarity import PerceptualImageHasher

hasher = PerceptualImageHasher()

# Compute perceptual hash
hash1 = hasher.compute_hash(Path("image1.jpg"), algorithm="phash")

# Compare two images
result = hasher.compare_images(
    Path("image1.jpg"),
    Path("image2.jpg"),
    algorithm="phash"
)
print(f"Similarity: {result.similarity:.1%}")
print(f"Distance: {result.distance}")

# Find similar images
similar = hasher.find_similar_images(
    Path("reference.jpg"),
    candidates=[Path("img1.jpg"), Path("img2.jpg"), Path("img3.jpg")],
    threshold=0.90,
    algorithm="phash"
)
for path, result in similar:
    print(f"{path.name}: {result.similarity:.1%} similar")
```

**Available Algorithms:**

- `phash` - Perceptual hash (default, best for general use)
- `dhash` - Difference hash (good for cropping/scaling)
- `whash` - Wavelet hash (robust to compression)
- `ahash` - Average hash (fastest, less accurate)

#### `TextSimilarity`

Text-based similarity using Levenshtein distance.

```python
from semantic_similarity import TextSimilarity

text_sim = TextSimilarity()

# Compare two text strings
similarity = text_sim.compute_levenshtein("hello world", "hello word")
print(f"Similarity: {similarity:.1%}")

# Compare two text files
result = text_sim.compare_files(
    Path("document1.txt"),
    Path("document2.txt")
)
print(f"Similarity: {result.similarity:.1%}")

# Find similar text files
similar = text_sim.find_similar_text_files(
    Path("reference.txt"),
    candidates=[Path("doc1.txt"), Path("doc2.txt")],
    threshold=0.90
)
```

#### `FuzzyMatcher`

Fuzzy matching for approximate filename duplicates.

```python
from semantic_similarity import FuzzyMatcher

matcher = FuzzyMatcher()

# Fuzzy match two filenames
similarity = matcher.fuzzy_match_filenames(
    "Meeting Notes 2024.txt",
    "Meeting Notes 2024 (1).txt"
)
print(f"Similarity: {similarity:.1%}")

# Find fuzzy duplicates in a list
filenames = [
    "report_2024.pdf",
    "report_2024 (copy).pdf",
    "Report_2024_final.pdf",
    "summary.txt"
]
duplicates = matcher.find_fuzzy_duplicates(filenames, threshold=0.85)
for name, matches in duplicates.items():
    print(f"{name} similar to: {', '.join(matches)}")
```

#### `SemanticSimilarityDetector`

High-level interface for all similarity detection.

```python
from semantic_similarity import SemanticSimilarityDetector, SimilarityMetric

detector = SemanticSimilarityDetector()

# Auto-detect similarity type
result = detector.detect_similar(Path("file1.jpg"), Path("file2.jpg"))

# Explicit similarity type
result = detector.detect_similar(
    Path("doc1.txt"),
    Path("doc2.txt"),
    similarity_type=SimilarityMetric.TEXT_SIMILARITY
)

# Check capabilities
capabilities = detector.get_capabilities()
if capabilities["perceptual_image"]:
    print("Image similarity available")
```

### Data Classes

#### `SimilarityResult`

```python
@dataclass
class SimilarityResult:
    metric: SimilarityMetric
    similarity: float  # 0.0 to 1.0
    distance: Optional[float]
    details: Optional[Dict]
    
    def is_similar(self, threshold: float = 0.90) -> bool:
        """Check if similarity exceeds threshold"""
```

---

## ml_recommender

Intelligent recommendations for duplicate management.

### Classes

#### `QualityAssessor`

Assess file quality for smart selection.

```python
from ml_recommender import QualityAssessor, ContentType

assessor = QualityAssessor()

# Assess image quality
quality = assessor.assess_image_quality(Path("photo.jpg"))
print(f"Quality score: {quality.overall_score:.2f}")
print(f"Resolution: {quality.details['resolution']} pixels")
print(f"Size: {quality.details['file_size']} bytes")

# Assess generic file quality
quality = assessor.assess_file_quality(
    Path("document.pdf"),
    content_type=ContentType.DOCUMENT
)
```

**Quality Metrics:**

- **RESOLUTION** - Image resolution (higher is better)
- **FILE_SIZE** - File size (moderate is best)
- **COMPRESSION** - Compression ratio (moderate is best)
- **MODIFICATION_DATE** - File age (recent is better)
- **LOCATION** - Directory desirability

**Location Scoring:**

- High priority (1.0): Documents, Pictures, Projects, Work
- Medium priority (0.7): Desktop, Videos, Music
- Low priority (0.3): Downloads, Temp, Cache
- Very low (0.1): Recycle, Trash, Backup

#### `SmartSelector`

Select best file from duplicates.

```python
from ml_recommender import SmartSelector

selector = SmartSelector()

# Select best file from duplicates
duplicates = [
    Path("photo1.jpg"),
    Path("photo1_copy.jpg"),
    Path("photo1_lowres.jpg")
]
best_file, files_to_remove = selector.select_best(duplicates)

print(f"Keep: {best_file}")
print(f"Remove: {', '.join(str(f) for f in files_to_remove)}")
```

#### `IntelligentRecommender`

Generate comprehensive recommendations.

```python
from ml_recommender import IntelligentRecommender, RecommendationAction

recommender = IntelligentRecommender()

# Get recommendation for a single file
duplicate_group = [Path("file1.txt"), Path("file2.txt"), Path("file3.txt")]
recommendation = recommender.recommend_action(
    Path("file2.txt"),
    duplicate_group
)

print(f"Action: {recommendation.action.value}")
print(f"Confidence: {recommendation.confidence:.1%}")
print(f"Reason: {recommendation.reason}")

# Recommendations for entire group
recommendations = recommender.recommend_for_group(duplicate_group)
for rec in recommendations:
    print(f"{rec.file_path.name}: {rec.action.value} ({rec.confidence:.1%})")

# Generate summary
summary = recommender.generate_summary(recommendations)
print(f"Total files: {summary['total_files']}")
print(f"High confidence: {summary['high_confidence']}")
print(f"Needs review: {summary['needs_review']}")
print(f"Actions: {summary['actions']}")
```

### Data Classes

#### `RecommendationAction` (Enum)

```python
class RecommendationAction(Enum):
    KEEP = "keep"
    DELETE = "delete"
    MOVE_TO_ARCHIVE = "move_to_archive"
    REVIEW_MANUALLY = "review_manually"
    MERGE = "merge"
```

#### `DuplicateRecommendation`

```python
@dataclass
class DuplicateRecommendation:
    file_path: Path
    action: RecommendationAction
    confidence: float
    quality_score: Optional[QualityScore]
    reason: Optional[str]
    alternatives: List[Tuple[RecommendationAction, float]]
```

#### `QualityScore`

```python
@dataclass
class QualityScore:
    overall_score: float  # 0.0 to 1.0
    metrics: Dict[QualityMetric, float]
    details: Dict[str, any]
    
    def is_better_than(self, other: QualityScore) -> bool:
        """Compare with another quality score"""
```

---

## Installation

### Required Dependencies

```bash
# Core ML
pip install scikit-learn numpy joblib

# Content Classification
pip install python-magic

# Image Similarity
pip install Pillow imagehash

# Text Similarity
pip install python-Levenshtein
```

### Optional Dependencies

```bash
# Advanced text embeddings (large download)
pip install sentence-transformers

# Deep learning (large download)
pip install torch
```

---

## Usage Examples

### Complete Workflow

```python
from pathlib import Path
from content_classifier import ContentClassifier
from semantic_similarity import SemanticSimilarityDetector
from ml_recommender import IntelligentRecommender

# Initialize components
classifier = ContentClassifier()
detector = SemanticSimilarityDetector()
recommender = IntelligentRecommender()

# Scan directory
scan_dir = Path("/data/photos")
files = list(scan_dir.glob("*.jpg"))

# Classify files
print("Classifying files...")
classifications = classifier.classify_batch(files)

# Find duplicates (exact and semantic)
duplicates = {}
for i, file1 in enumerate(files):
    for file2 in files[i+1:]:
        result = detector.detect_similar(file1, file2)
        if result and result.similarity > 0.90:
            # Add to duplicate group
            group_key = min(file1, file2)
            if group_key not in duplicates:
                duplicates[group_key] = [file1]
            if file2 not in duplicates[group_key]:
                duplicates[group_key].append(file2)

# Get recommendations for each duplicate group
print("\nGenerating recommendations...")
for group_files in duplicates.values():
    recommendations = recommender.recommend_for_group(group_files)
    
    print(f"\nDuplicate group ({len(group_files)} files):")
    for rec in recommendations:
        print(f"  {rec.file_path.name}")
        print(f"    Action: {rec.action.value}")
        print(f"    Confidence: {rec.confidence:.1%}")
        print(f"    Quality: {rec.quality_score.overall_score:.2f}")
```

---

## Performance

### Benchmarks

- **Content Classification**: 5,000+ files/second
- **Image Similarity**: 100-500 comparisons/second
- **Text Similarity**: 50-200 comparisons/second
- **Quality Assessment**: 1,000+ files/second
- **Recommendation Generation**: 500+ files/second

### Memory Usage

- Base ML modules: ~50 MB
- Trained models: 5-50 MB (depending on model)
- Image processing: ~100 MB per 1000 images
- Peak memory: <500 MB for typical workloads

---

## Troubleshooting

### Common Issues

**Issue**: `ImportError: No module named 'sklearn'`  
**Solution**: Install scikit-learn: `pip install scikit-learn`

**Issue**: `python-magic not available`  
**Solution**: Install python-magic: `pip install python-magic`  
On Windows, also install: `pip install python-magic-bin`

**Issue**: Image similarity not working  
**Solution**: Install dependencies: `pip install Pillow imagehash`

**Issue**: Low classification accuracy  
**Solution**: Train custom model on your specific file types

---

## API Reference Summary

| Module | Main Classes | Purpose |
|--------|--------------|---------|
| ml_foundation | MLPipeline, FeatureExtractor, MLManager | ML infrastructure |
| content_classifier | ContentClassifier | File classification |
| semantic_similarity | PerceptualImageHasher, TextSimilarity, FuzzyMatcher | Near-duplicate detection |
| ml_recommender | QualityAssessor, SmartSelector, IntelligentRecommender | Smart recommendations |

---

**For more information, see:**

- [ROADMAP.md](ROADMAP.md) - Development roadmap
- [PERFORMANCE_GUIDE.md](PERFORMANCE_GUIDE.md) - Optimization tips
- [QUICK_START.md](QUICK_START.md) - Getting started guide
