# Contributing to Duplicate Detector

Thank you for considering contributing to the world's most advanced duplicate file detection system! We welcome contributions of all kinds.

## 🎯 Current Development Focus

We're executing a comprehensive [18-month roadmap](docs/ROADMAP.md) with the following sprints:

- **Sprint 1 (Months 1-3)**: Performance & Algorithms - **80% Complete** ✅
  - Phase 1: High-performance hashing (xxHash3, BLAKE3) ✅
  - Phase 2: Advanced deduplication (CDC, Bloom, LSH) ✅
  - Phase 3: GPU acceleration (CUDA/OpenCL) 🔄 **PRIORITY**
  
- **Sprint 2 (Months 4-6)**: AI/ML Intelligence Layer 🎯 **NEXT**
- **Sprint 3 (Months 7-9)**: Cloud & Distributed Systems
- **Sprint 4 (Months 10-12)**: Enterprise Features
- **Sprint 5 (Months 13-15)**: APIs & Integrations
- **Sprint 6 (Months 16-18)**: Global Scale

See [docs/ROADMAP.md](docs/ROADMAP.md) for detailed sprint plans.

## 🚀 How to Contribute

### Quick Start

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:

   ```bash
   git clone https://github.com/YOUR_USERNAME/duplicate-finder.git
   cd duplicate-finder
   ```

3. **Set up the development environment**:

   ```bash
   # Windows
   .\setup_and_verify.ps1
   
   # Linux/macOS/WSL
   chmod +x setup_and_verify.sh
   ./setup_and_verify.sh
   ```

4. **Create a feature branch**:

   ```bash
   git checkout -b feature/your-feature-name
   ```

5. **Make your changes** and commit them
6. **Push to your fork** and submit a pull request

### Development Environment

**Requirements:**

- Python 3.8+
- Git
- (Optional) CUDA toolkit for GPU features
- (Optional) Docker for testing

**Install Dependencies:**

```bash
pip install -r requirements.txt
```

**Key Dependencies:**

- `xxhash>=3.4.0` - Ultra-fast hashing
- `blake3>=0.4.1` - Cryptographic hashing
- `mmh3>=4.1.0` - MurmurHash3 for Bloom filters
- `pytest>=7.4.0` - Testing framework
- `psutil` - System monitoring
- `PyYAML` - Configuration

## 📋 Contribution Guidelines

### Code Style

- Follow **PEP 8** style guidelines
- Use **type hints** for function signatures
- Write **docstrings** for all public functions/classes
- Keep functions **focused and small** (<50 lines when possible)
- Use **meaningful variable names**

**Example:**

```python
def calculate_file_hash(
    file_path: Path,
    algorithm: str = "xxhash",
    chunk_size: int = 65536
) -> str:
    """
    Calculate hash of a file using specified algorithm.
    
    Args:
        file_path: Path to file to hash
        algorithm: Hash algorithm ("xxhash", "blake3", "sha256")
        chunk_size: Bytes to read per iteration
        
    Returns:
        Hexadecimal hash string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If algorithm is unsupported
    """
    # Implementation here
```

### Testing

- **All new features must include tests**
- Aim for **>90% code coverage**
- Test on **multiple platforms** (Windows, Linux, macOS)
- Include **performance benchmarks** for optimization work

**Run Tests:**

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_advanced_dedup.py -v

# With coverage
pytest tests/ --cov=src --cov-report=html

# Performance benchmarks
python tests/benchmark_performance.py
```

### Documentation

- Update relevant documentation in `docs/`
- Add examples to `examples/` for new features
- Update [CHANGELOG.md](docs/CHANGELOG.md)
- Include inline code comments for complex logic

### Commit Messages

Use clear, descriptive commit messages:

```
type(scope): Brief description

Detailed explanation if needed.

Fixes #123
```

**Types:**

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Test additions/changes
- `perf`: Performance improvements
- `refactor`: Code restructuring
- `style`: Formatting changes
- `chore`: Build/tooling changes

**Examples:**

```
feat(hash): Add GPU-accelerated CUDA kernel for xxHash3

Implements CUDA kernel for parallel hash computation achieving
5-10x speedup on NVIDIA GPUs with compute capability 6.0+.

Closes #42

---

fix(dedup): Fix CDC chunking boundary detection for small files

Small files (<16KB) were not being properly chunked. Now handles
edge case by adjusting minimum chunk size dynamically.

Fixes #89
```

## 🎯 Areas Needing Contribution

### High Priority (Sprint 1 Phase 3)

1. **GPU Acceleration** 🔥
   - CUDA kernels for parallel chunking
   - OpenCL fallback for AMD/Intel GPUs
   - GPU-accelerated hash computation
   - Batch processing pipeline
   - Skills needed: CUDA, OpenCL, GPU optimization

2. **Integration & Testing**
   - Integrate advanced dedup into main CLI
   - Cross-platform testing (Windows/Linux/macOS/WSL)
   - Real-world dataset benchmarks
   - Skills needed: Python, testing, DevOps

### Medium Priority (Sprint 2)

1. **AI/ML Features**
   - Content-aware file categorization
   - ML duplicate prediction
   - Semantic similarity detection
   - Smart file organization
   - Skills needed: ML/AI, scikit-learn, TensorFlow/PyTorch

2. **Documentation & Examples**
   - Tutorial videos
   - Use case documentation
   - API examples
   - Skills needed: Technical writing, video editing

### Future Sprints

1. **Cloud Integration** (Sprint 3)
   - AWS S3, Azure Blob, Google Cloud Storage support
   - Distributed processing
   - Skills needed: Cloud platforms, distributed systems

2. **Enterprise Features** (Sprint 4)
   - Active Directory integration
   - Audit logging
   - Role-based access control
   - Skills needed: Security, enterprise systems

## 🐛 Reporting Bugs

Use GitHub Issues with the bug template:

1. **Search existing issues** first
2. **Use the bug report template**
3. Include:
   - Python version (`python --version`)
   - OS and version
   - Steps to reproduce
   - Expected vs actual behavior
   - Relevant logs/errors
   - Sample data (if possible)

**Example:**

```
**Bug**: CDC chunking crashes on binary files >2GB

**Environment:**
- OS: Windows 11
- Python: 3.11.5
- Version: 4.0.0-sprint1-phase2

**Steps:**
1. Run: python dup-detector.py scan --root C:\LargeFiles
2. Process file: bigfile.bin (2.5 GB)
3. Crash with MemoryError

**Expected**: Should chunk file without loading all into memory

**Actual**: MemoryError after ~2GB processed

**Logs**: [Attach log file]
```

## 💡 Suggesting Features

Use GitHub Issues with the feature request template:

1. **Check the roadmap** first: [docs/ROADMAP.md](docs/ROADMAP.md)
2. **Search existing requests**
3. **Describe the use case** clearly
4. **Explain the benefit**
5. **Suggest implementation** (optional)

## 🔍 Code Review Process

1. **Automated checks** must pass:
   - Tests (pytest)
   - Linting (flake8, black)
   - Type checking (mypy)

2. **Manual review** by maintainers:
   - Code quality
   - Architecture fit
   - Documentation completeness
   - Test coverage

3. **Feedback** incorporated
4. **Approval** and merge

**Typical timeline**: 1-7 days depending on complexity

## 📚 Resources

### Documentation

- [Quick Start Guide](docs/QUICK_START.md)
- [Architecture Overview](docs/API.md)
- [Configuration Guide](docs/CONFIGURATION.md)
- [Production Deployment](docs/PRODUCTION_GUIDE.md)
- [Sprint Documentation](docs/)

### Key Files

- `src/high_performance_hash.py` - Fast hashing algorithms
- `src/advanced_dedup.py` - CDC, Bloom filters, LSH
- `src/enhanced_core.py` - Main duplicate detection engine
- `src/enhanced_config.py` - Configuration management
- `tests/` - Test suites

### External Resources

- [FastCDC Paper](https://www.usenix.org/system/files/conference/atc16/atc16-paper-xia.pdf)
- [Bloom Filters](https://en.wikipedia.org/wiki/Bloom_filter)
- [Locality-Sensitive Hashing](https://en.wikipedia.org/wiki/Locality-sensitive_hashing)
- [xxHash](https://cyan4973.github.io/xxHash/)
- [BLAKE3](https://github.com/BLAKE3-team/BLAKE3)

## 🤝 Community

### Getting Help

- **GitHub Discussions**: Ask questions, share ideas
- **GitHub Issues**: Report bugs, request features
- **Documentation**: Check `docs/` first

### Recognition

Contributors are recognized in:

- [CHANGELOG.md](docs/CHANGELOG.md)
- Release notes
- GitHub contributors page

Significant contributions may be featured in the README!

## ⚖️ License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License). See [LICENSE](LICENSE) for details.

## 🎉 Thank You

Every contribution, no matter how small, helps make this project better. Whether you're fixing a typo, adding a feature, or improving documentation - **thank you for being part of making the world's best duplicate detector!**

---

**Questions?** Open a GitHub Discussion or contact the maintainers.

**Ready to contribute?** Check out our [current sprint priorities](docs/ROADMAP.md) and pick an issue!
