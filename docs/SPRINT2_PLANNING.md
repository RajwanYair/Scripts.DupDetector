# Sprint 2 Planning: AI/ML Intelligence Layer

## Week 5-8 Implementation Plan

**Goal:** Transform duplicate detection into intelligent content-aware organization system  
**Duration:** 4 weeks  
**Priority:** High (Next sprint after Sprint 1)

---

## 🎯 Sprint Objectives

### Primary Goals

1. **Content-Aware Classification** - Automatically categorize files by type and content
2. **Semantic Similarity** - Find duplicates based on meaning, not just bytes
3. **Smart Organization** - AI-powered suggestions for file organization
4. **Anomaly Detection** - Identify unusual duplicate patterns

### Success Metrics

- 95% classification accuracy
- <2s semantic analysis per 1000 files
- 80% reduction in user decisions
- 90% precision in anomaly detection
- Zero false negatives on exact duplicates

---

## 📋 Phase 1: ML Foundation (Week 5)

### Objectives

- Framework selection and integration
- Training pipeline setup
- Basic content classification

### Tasks

#### 1.1 Framework Selection & Setup

**Estimated:** 1 day

Frameworks to integrate:

- **scikit-learn** - Traditional ML (classification, clustering)
- **sentence-transformers** - Text semantic similarity
- **Pillow-SIMD** - Fast image processing
- **imagehash** - Perceptual image hashing
- **librosa** - Audio analysis (optional)

```bash
pip install scikit-learn sentence-transformers pillow-simd imagehash
pip install librosa  # Optional: audio analysis
```

**Deliverable:** [src/ml_foundation.py](../src/ml_foundation.py)

#### 1.2 Content Type Classification

**Estimated:** 2 days

Classify files into categories:

- **Text:** Documents, code, logs
- **Images:** Photos, graphics, screenshots
- **Audio:** Music, podcasts, recordings
- **Video:** Movies, clips, recordings
- **Archives:** ZIP, TAR, compressed files
- **Executables:** Binaries, installers

**Approach:**

1. MIME type detection (fast, 90% accurate)
2. Magic number validation
3. Content analysis (for ambiguous cases)

```python
class ContentClassifier:
    """Classify files by content type"""
    
    def classify(self, file_path: Path) -> ContentType:
        """
        Returns: ContentType enum with confidence score
        """
        # Phase 1: MIME type (fast)
        mime_type = magic.from_file(file_path, mime=True)
        
        # Phase 2: Magic numbers (validation)
        with open(file_path, 'rb') as f:
            header = f.read(512)
            
        # Phase 3: Content analysis (if needed)
        if confidence < 0.9:
            content_type = self._analyze_content(file_path)
            
        return ContentType(type=type, confidence=confidence)
```

**Deliverable:** [src/content_classifier.py](../src/content_classifier.py)

#### 1.3 Training Dataset Preparation

**Estimated:** 1 day

Create labeled training dataset:

- 1000 text files (various formats)
- 1000 images (JPEG, PNG, GIF)
- 500 audio files (MP3, WAV, FLAC)
- 500 video files (MP4, AVI, MKV)
- 500 archives (ZIP, TAR, 7Z)

**Sources:**

- Public datasets (ImageNet, Common Crawl)
- Generated test data
- User-contributed samples (anonymized)

**Deliverable:** [tests/datasets/ml_training/](../tests/datasets/ml_training/)

#### 1.4 Model Training Pipeline

**Estimated:** 1 day

```python
class MLPipeline:
    """ML model training and evaluation pipeline"""
    
    def train(self, dataset: Dataset) -> Model:
        """Train classification model"""
        
    def evaluate(self, model: Model, test_set: Dataset) -> Metrics:
        """Evaluate model performance"""
        
    def save_model(self, model: Model, path: Path):
        """Persist trained model"""
```

**Metrics:**

- Accuracy (overall)
- Precision per class
- Recall per class
- F1 score
- Confusion matrix

**Deliverable:** [src/ml_pipeline.py](../src/ml_pipeline.py)

---

## 📋 Phase 2: Semantic Analysis (Week 6-7)

### Objectives

- Text semantic similarity
- Image perceptual similarity
- Audio fingerprinting
- Video scene detection

### Tasks

#### 2.1 Text Semantic Similarity

**Estimated:** 3 days

Use sentence-transformers for meaning-based comparison:

```python
from sentence_transformers import SentenceTransformer

class TextSimilarity:
    """Semantic similarity for text files"""
    
    def __init__(self):
        # Pre-trained model (all-MiniLM-L6-v2)
        # Fast: 5000 sentences/sec on CPU
        # Accurate: 82% semantic similarity
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
    def extract_embeddings(self, text: str) -> np.ndarray:
        """Convert text to 384-dim vector"""
        return self.model.encode(text)
        
    def similarity(self, text1: str, text2: str) -> float:
        """Cosine similarity (0-1)"""
        emb1 = self.extract_embeddings(text1)
        emb2 = self.extract_embeddings(text2)
        return cosine_similarity(emb1, emb2)
        
    def find_similar_documents(self, 
                                query: str,
                                documents: List[str],
                                threshold: float = 0.8) -> List[Tuple[int, float]]:
        """Find semantically similar documents"""
        query_emb = self.extract_embeddings(query)
        doc_embeddings = self.model.encode(documents)
        
        similarities = cosine_similarity([query_emb], doc_embeddings)[0]
        matches = [(i, sim) for i, sim in enumerate(similarities) if sim >= threshold]
        
        return sorted(matches, key=lambda x: x[1], reverse=True)
```

**Use Cases:**

- Find similar documents (rewrites, translations)
- Group related files (reports, meeting notes)
- Detect plagiarism
- Version comparison

**Deliverable:** [src/text_similarity.py](../src/text_similarity.py)

#### 2.2 Image Perceptual Similarity

**Estimated:** 2 days

Use perceptual hashing for near-duplicate images:

```python
import imagehash
from PIL import Image

class ImageSimilarity:
    """Perceptual similarity for images"""
    
    def __init__(self, hash_size: int = 16):
        self.hash_size = hash_size
        
    def compute_hash(self, image_path: Path) -> str:
        """
        Perceptual hash (pHash) - resistant to:
        - Resizing
        - Compression
        - Minor edits
        - Watermarks
        """
        img = Image.open(image_path)
        return str(imagehash.phash(img, hash_size=self.hash_size))
        
    def similarity(self, hash1: str, hash2: str) -> float:
        """Hamming distance → similarity score"""
        h1 = imagehash.hex_to_hash(hash1)
        h2 = imagehash.hex_to_hash(hash2)
        distance = h1 - h2  # Hamming distance
        max_distance = self.hash_size ** 2
        return 1 - (distance / max_distance)
        
    def find_similar_images(self,
                             query_hash: str,
                             image_hashes: Dict[Path, str],
                             threshold: float = 0.9) -> List[Path]:
        """Find visually similar images"""
        similar = []
        for path, img_hash in image_hashes.items():
            if self.similarity(query_hash, img_hash) >= threshold:
                similar.append(path)
        return similar
```

**Additional Algorithms:**

- **Average Hash (aHash)** - Fastest, less accurate
- **Perceptual Hash (pHash)** - Balanced (recommended)
- **Difference Hash (dHash)** - Good for gradients
- **Wavelet Hash (wHash)** - Best accuracy, slower

**Use Cases:**

- Find edited photos (filters, crops)
- Detect duplicate screenshots
- Group similar images
- Find stock photo variations

**Deliverable:** [src/image_similarity.py](../src/image_similarity.py)

#### 2.3 Audio Fingerprinting

**Estimated:** 2 days

Use acoustic fingerprinting for audio similarity:

```python
import librosa

class AudioSimilarity:
    """Audio fingerprinting and similarity"""
    
    def extract_fingerprint(self, audio_path: Path) -> np.ndarray:
        """
        Extract audio features:
        - MFCC (Mel-frequency cepstral coefficients)
        - Chroma features
        - Spectral contrast
        - Tempo/beat
        """
        y, sr = librosa.load(audio_path, duration=30)  # First 30s
        
        # MFCC (voice/instrument characteristics)
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        
        # Chroma (pitch content)
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        
        # Combine features
        return np.concatenate([
            np.mean(mfcc, axis=1),
            np.std(mfcc, axis=1),
            np.mean(chroma, axis=1)
        ])
        
    def similarity(self, fp1: np.ndarray, fp2: np.ndarray) -> float:
        """Cosine similarity of fingerprints"""
        return cosine_similarity([fp1], [fp2])[0][0]
```

**Use Cases:**

- Find duplicate songs (different formats/bitrates)
- Detect remixes/covers
- Group podcast episodes
- Find audio clips in videos

**Deliverable:** [src/audio_similarity.py](../src/audio_similarity.py)

---

## 📋 Phase 3: Smart Organization (Week 8)

### Objectives

- AI-powered organization suggestions
- Intelligent file grouping
- Anomaly detection
- Automated cleanup recommendations

### Tasks

#### 3.1 Organization Strategy Engine

**Estimated:** 2 days

```python
from typing import List, Dict
from dataclasses import dataclass

@dataclass
class OrganizationStrategy:
    """AI-suggested organization strategy"""
    strategy_type: str  # 'by_date', 'by_type', 'by_content', 'by_project'
    confidence: float
    suggested_structure: Dict[str, List[Path]]
    reasoning: str
    estimated_space_saved: int
    estimated_time_saved: int

class OrganizationEngine:
    """AI-powered file organization suggestions"""
    
    def analyze_directory(self, path: Path) -> Dict:
        """Analyze directory structure and content"""
        # Collect statistics
        stats = {
            'total_files': 0,
            'total_size': 0,
            'file_types': Counter(),
            'creation_dates': [],
            'modification_dates': [],
            'duplicate_groups': [],
            'content_clusters': []
        }
        
        # Analyze patterns
        return stats
        
    def suggest_organization(self, 
                              directory_stats: Dict) -> List[OrganizationStrategy]:
        """Generate AI-powered organization suggestions"""
        
        strategies = []
        
        # Strategy 1: By file type
        if self._has_mixed_types(directory_stats):
            strategies.append(self._suggest_type_organization(directory_stats))
            
        # Strategy 2: By date
        if self._has_date_pattern(directory_stats):
            strategies.append(self._suggest_date_organization(directory_stats))
            
        # Strategy 3: By content/project
        if self._has_content_clusters(directory_stats):
            strategies.append(self._suggest_content_organization(directory_stats))
            
        # Strategy 4: Duplicate cleanup
        if directory_stats['duplicate_groups']:
            strategies.append(self._suggest_duplicate_cleanup(directory_stats))
            
        # Sort by confidence and impact
        return sorted(strategies, 
                       key=lambda s: s.confidence * s.estimated_space_saved,
                       reverse=True)
    
    def _suggest_type_organization(self, stats: Dict) -> OrganizationStrategy:
        """Suggest organization by file type"""
        structure = {}
        
        for file_type, files in stats['files_by_type'].items():
            category = self._categorize_type(file_type)
            structure[category] = files
            
        return OrganizationStrategy(
            strategy_type='by_type',
            confidence=0.85,
            suggested_structure=structure,
            reasoning="Files are mixed types with clear categories",
            estimated_space_saved=self._calculate_space_saved(structure),
            estimated_time_saved=self._calculate_time_saved(structure)
        )
```

**Deliverable:** [src/organization_engine.py](../src/organization_engine.py)

#### 3.2 Anomaly Detection

**Estimated:** 2 days

Detect unusual patterns:

- Duplicate files in unexpected locations
- Suspicious file naming patterns
- Unusual file sizes (e.g., 0 bytes, >10GB)
- Files with anomalous timestamps
- Excessive duplicates (>100 copies)

```python
class AnomalyDetector:
    """Detect unusual duplicate patterns"""
    
    def detect_anomalies(self, 
                          duplicate_groups: List[List[Path]]) -> List[Anomaly]:
        """Find anomalous duplicate patterns"""
        
        anomalies = []
        
        # Anomaly 1: Excessive duplication
        for group in duplicate_groups:
            if len(group) > 100:
                anomalies.append(Anomaly(
                    type='excessive_duplication',
                    severity='high',
                    description=f"{len(group)} copies of same file",
                    files=group,
                    recommendation="Investigate automated duplication process"
                ))
                
        # Anomaly 2: Unexpected locations
        for group in duplicate_groups:
            locations = [f.parent for f in group]
            if self._are_unexpected_locations(locations):
                anomalies.append(Anomaly(
                    type='unexpected_location',
                    severity='medium',
                    description="Duplicates in unrelated directories",
                    files=group,
                    recommendation="Consider consolidating to single location"
                ))
                
        # Anomaly 3: Size anomalies
        zero_byte_files = [f for group in duplicate_groups 
                            for f in group if f.stat().st_size == 0]
        if zero_byte_files:
            anomalies.append(Anomaly(
                type='zero_byte_files',
                severity='high',
                description=f"{len(zero_byte_files)} zero-byte duplicate files",
                files=zero_byte_files,
                recommendation="Delete zero-byte files (likely corruption)"
            ))
            
        return anomalies
```

**Deliverable:** [src/anomaly_detector.py](../src/anomaly_detector.py)

#### 3.3 Automated Cleanup Recommendations

**Estimated:** 1 day

```python
class CleanupRecommendations:
    """Generate automated cleanup suggestions"""
    
    def recommend_cleanup(self,
                           duplicate_groups: List[List[Path]],
                           anomalies: List[Anomaly]) -> List[CleanupAction]:
        """Generate prioritized cleanup actions"""
        
        actions = []
        
        # Priority 1: Delete zero-byte files
        zero_byte = [f for a in anomalies if a.type == 'zero_byte_files' 
                      for f in a.files]
        if zero_byte:
            actions.append(CleanupAction(
                priority=1,
                action_type='delete',
                files=zero_byte,
                space_saved=0,
                reasoning="Zero-byte files are corrupted/useless",
                confidence=0.99,
                reversible=False  # No data loss
            ))
            
        # Priority 2: Delete obvious duplicates
        for group in duplicate_groups:
            # Keep newest, delete older
            sorted_files = sorted(group, key=lambda f: f.stat().st_mtime, reverse=True)
            keep = sorted_files[0]
            delete = sorted_files[1:]
            
            actions.append(CleanupAction(
                priority=2,
                action_type='delete',
                files=delete,
                keep_file=keep,
                space_saved=sum(f.stat().st_size for f in delete),
                reasoning=f"Keep newest copy ({keep}), delete {len(delete)} older",
                confidence=0.95,
                reversible=True  # Can restore from keep_file
            ))
            
        return sorted(actions, key=lambda a: (a.priority, -a.space_saved))
```

**Deliverable:** [src/cleanup_recommendations.py](../src/cleanup_recommendations.py)

---

## 🧪 Testing Strategy

### Unit Tests

- Content classification accuracy (95% target)
- Semantic similarity correctness
- Perceptual hash collision rate
- Organization suggestion quality

### Integration Tests

- End-to-end ML pipeline
- Real-world dataset testing
- Performance benchmarks (<2s per 1000 files)

### Test Datasets

- 10,000 labeled files (all types)
- Known duplicate pairs (exact + semantic)
- Known non-duplicates (false positive detection)

**Deliverables:**

- [tests/test_ml.py](../tests/test_ml.py)
- [tests/test_semantic_similarity.py](../tests/test_semantic_similarity.py)
- [tests/test_organization.py](../tests/test_organization.py)

---

## 📊 Success Metrics & KPIs

### Performance Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Classification accuracy | 95% | Test on 1000-file dataset |
| Semantic analysis speed | <2s per 1000 files | Benchmark on CPU |
| False positive rate | <1% | Manual review of 100 suggestions |
| User decision reduction | 80% | Before/after comparison |
| Anomaly precision | 90% | Manual validation |

### Quality Metrics

- Zero false negatives on exact duplicates
- <5% false positives on near-duplicates
- Organization suggestions accepted >70% of the time
- Anomaly alerts actionable >90% of the time

---

## 🚀 Integration & Deployment

### Configuration Extensions

```yaml
# ML/AI features
ml_enabled: true
content_classification: true
semantic_similarity: true
similarity_threshold: 0.85

# Text analysis
text_similarity_model: 'all-MiniLM-L6-v2'
text_min_length: 100  # chars

# Image analysis
image_perceptual_hash: true
image_hash_size: 16
image_similarity_threshold: 0.90

# Smart organization
auto_suggest_organization: true
organization_confidence_threshold: 0.70

# Anomaly detection
detect_anomalies: true
anomaly_sensitivity: 'medium'  # low|medium|high
```

### CLI Integration

```bash
# Semantic duplicate detection
dupdetector scan /path --semantic --threshold 0.85

# Get organization suggestions
dupdetector analyze /path --suggest-organization

# Detect anomalies
dupdetector analyze /path --detect-anomalies

# Automated cleanup
dupdetector cleanup /path --auto --dry-run
```

### GUI Integration

- New tab: "Smart Analysis"
- Content classification view
- Semantic similarity explorer
- Organization suggestions panel
- Anomaly alerts dashboard

---

## 📦 Dependencies

### Required Packages

```txt
# ML/AI frameworks
scikit-learn>=1.3.0
sentence-transformers>=2.2.0
numpy>=1.24.0
scipy>=1.10.0

# Image analysis
Pillow-SIMD>=9.5.0
imagehash>=4.3.0

# Audio analysis (optional)
librosa>=0.10.0  # Optional

# Utilities
python-magic>=0.4.27
```

### Optional GPU Acceleration

```txt
# For faster ML inference
torch>=2.0.0  # With CUDA support
onnxruntime-gpu>=1.15.0
```

---

## 🎓 Learning Resources

### ML/AI Concepts

- [Sentence Transformers Documentation](https://www.sbert.net/)
- [Perceptual Hashing Explained](https://www.hackerfactor.com/blog/index.php?/archives/432-Looks-Like-It.html)
- [Audio Fingerprinting Tutorial](https://www.ee.columbia.edu/~dpwe/papers/Wang03-shazam.pdf)

### Implementation Guides

- [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html)
- [Librosa Tutorials](https://librosa.org/doc/latest/tutorial.html)

---

## ⏱️ Timeline & Milestones

### Week 5: Foundation

- [ ] Day 1-2: Framework setup & content classification
- [ ] Day 3-4: Training dataset preparation
- [ ] Day 5: Model training pipeline & evaluation

**Milestone:** Content classification working with 90% accuracy

### Week 6: Text & Images

- [ ] Day 1-3: Text semantic similarity implementation
- [ ] Day 4-5: Image perceptual similarity implementation

**Milestone:** Semantic text search functional, perceptual image matching operational

### Week 7: Audio & Refinement

- [ ] Day 1-2: Audio fingerprinting implementation
- [ ] Day 3-5: Performance optimization & testing

**Milestone:** All similarity algorithms operational, <2s per 1000 files

### Week 8: Smart Features

- [ ] Day 1-2: Organization engine implementation
- [ ] Day 3: Anomaly detection
- [ ] Day 4: Cleanup recommendations
- [ ] Day 5: Integration testing & documentation

**Milestone:** Sprint 2 complete, all features integrated

---

## 🎯 Sprint 2 Definition of Done

- [ ] All ML/AI features implemented and tested
- [ ] 95% classification accuracy achieved
- [ ] <2s semantic analysis per 1000 files
- [ ] 90% anomaly detection precision
- [ ] CLI and GUI integration complete
- [ ] Documentation updated (API, user guides)
- [ ] Test coverage >85%
- [ ] Benchmark report generated
- [ ] Production deployment ready

---

*Sprint 2 Planning Document*  
*Next: Sprint 3 - Cloud & Distributed Systems*
