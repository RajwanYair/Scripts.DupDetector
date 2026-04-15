# Project Structure

This document describes the standard GitHub directory structure for the Duplicate Detector project.

## 📁 Directory Overview

```
duplicate-finder/
├── .github/                    # GitHub-specific files
│   ├── ISSUE_TEMPLATE/        # Issue templates
│   │   ├── bug_report.md
│   │   ├── feature_request.md
│   │   └── performance_issue.md
│   └── PULL_REQUEST_TEMPLATE.md
│
├── docs/                       # All documentation
│   ├── API.md                 # API reference
│   ├── CHANGELOG.md           # Version history
│   ├── CONFIGURATION.md       # Configuration guide
│   ├── ENHANCEMENT_SUMMARY.md # Enhancement details
│   ├── FILE_GUIDE.md          # File navigation guide
│   ├── GUI_GUIDE.md           # GUI documentation
│   ├── INTEL_WSL_DEPLOYMENT_GUIDE.md  # Intel WSL setup
│   ├── PHASE2_COMPLETE.md     # Phase 2 summary
│   ├── PRODUCTION_GUIDE.md    # Production deployment
│   ├── QUICK_START.md         # Quick start guide
│   ├── README.md              # Docs index
│   ├── ROADMAP.md             # 18-month strategic plan
│   ├── SPRINT1_IMPLEMENTATION.md  # Sprint 1 overview
│   ├── SPRINT1_PERFORMANCE.md     # Phase 1 details
│   ├── SPRINT1_PHASE2.md          # Phase 2 details
│   └── TRANSFORMATION_SUMMARY.md  # Project transformation
│
├── src/                        # Source code
│   ├── advanced_dedup.py      # CDC, Bloom filters, LSH
│   ├── dup_finder_enhanced.py # Main application
│   ├── enhanced_config.py     # Configuration manager
│   ├── enhanced_core.py       # Core duplicate detection
│   ├── enhanced_logger.py     # Logging system
│   ├── enterprise_features.py # Enterprise features
│   ├── high_performance_hash.py  # Fast hashing
│   ├── temp_utils.py          # Cross-platform utilities
│   │
│   ├── cli/                   # Command-line interface
│   │   ├── __init__.py
│   │   ├── config_command.py
│   │   ├── deploy_command.py
│   │   ├── scan_command.py
│   │   ├── test_command.py
│   │   └── validate_command.py
│   │
│   └── gui/                   # Graphical interfaces
│       ├── __init__.py
│       ├── shared_gui.py
│       ├── tkinter_gui.py
│       └── web_gui.py
│
├── tests/                      # Test suites
│   ├── __init__.py
│   ├── benchmark_performance.py   # Performance benchmarks
│   ├── test_advanced_dedup.py     # Advanced dedup tests
│   ├── test_cli.py                # CLI tests
│   ├── test_config.py             # Configuration tests
│   ├── test_core.py               # Core algorithm tests
│   ├── test_gui.py                # GUI tests
│   ├── test_linux.py              # Linux-specific tests
│   ├── test_linux.sh              # Linux test script
│   ├── test_windows.py            # Windows-specific tests
│   ├── test_windows.bat           # Windows test script
│   └── verify_project.py          # Project verification
│
├── examples/                   # Usage examples
│   ├── advanced_config.py     # Advanced configuration
│   └── basic_scan.py          # Basic usage
│
├── scripts/                    # Utility scripts
│   ├── apply-spec.py          # Specification application
│   ├── deploy.py              # Deployment script
│   ├── deploy_wsl_intel.bat   # Intel WSL deployment (Windows)
│   ├── deploy_wsl_intel.ps1   # Intel WSL deployment (PowerShell)
│   ├── deploy_wsl_intel.sh    # Intel WSL deployment (Linux)
│   ├── install.bat            # Windows installer
│   ├── install.py             # Python installer
│   └── install.sh             # Linux/macOS installer
│
├── config/                     # Configuration files
│   ├── config.yaml            # Default configuration
│   └── config_intel.yaml      # Intel-specific config
│
├── CODE_OF_CONDUCT.md         # Community guidelines
├── CONTRIBUTING.md            # Contribution guide
├── dup-detector.py            # Main entry point
├── LICENSE                    # MIT License
├── README.md                  # Project overview
├── requirements.txt           # Python dependencies
├── setup.py                   # Package setup
├── setup_and_verify.ps1       # Windows setup script
├── setup_and_verify.sh        # Linux/macOS setup script
└── verify_sprint1.py          # Sprint 1 verification
```

## 📋 File Descriptions

### Root Level

| File | Purpose |
|------|---------|
| `README.md` | Project overview, quick start, badges |
| `LICENSE` | MIT License |
| `CONTRIBUTING.md` | How to contribute to the project |
| `CODE_OF_CONDUCT.md` | Community behavior guidelines |
| `requirements.txt` | Python package dependencies |
| `setup.py` | Python package installation |
| `dup-detector.py` | Main command-line entry point |
| `verify_sprint1.py` | Verify Sprint 1 features work |
| `setup_and_verify.ps1` | Windows automated setup |
| `setup_and_verify.sh` | Linux/macOS/WSL automated setup |

### `.github/` - GitHub Integration

| Directory/File | Purpose |
|----------------|---------|
| `ISSUE_TEMPLATE/` | Templates for bug reports, feature requests, performance issues |
| `PULL_REQUEST_TEMPLATE.md` | Template for pull requests |

**Future additions:**

- `workflows/` - GitHub Actions CI/CD
- `SECURITY.md` - Security policy
- `FUNDING.yml` - Sponsorship links

### `docs/` - Documentation

| File | Purpose |
|------|---------|
| `README.md` | Documentation index |
| `QUICK_START.md` | Get started in 5 minutes |
| `ROADMAP.md` | 18-month strategic plan (6 sprints) |
| `API.md` | Public API reference |
| `CONFIGURATION.md` | Configuration file format and options |
| `PRODUCTION_GUIDE.md` | Deployment best practices |
| `GUI_GUIDE.md` | GUI usage instructions |
| `CHANGELOG.md` | Version history and release notes |
| `SPRINT1_IMPLEMENTATION.md` | Sprint 1 overview |
| `SPRINT1_PERFORMANCE.md` | Phase 1: High-performance hashing |
| `SPRINT1_PHASE2.md` | Phase 2: Advanced deduplication |
| `PHASE2_COMPLETE.md` | Phase 2 completion summary |
| `TRANSFORMATION_SUMMARY.md` | Project evolution summary |
| `ENHANCEMENT_SUMMARY.md` | Feature enhancement details |
| `FILE_GUIDE.md` | Navigation guide for codebase |
| `INTEL_WSL_DEPLOYMENT_GUIDE.md` | Intel-specific WSL setup |

### `src/` - Source Code

#### Core Modules

| File | Purpose | Lines |
|------|---------|-------|
| `dup_finder_enhanced.py` | Main application entry point | 800+ |
| `enhanced_core.py` | Core duplicate detection algorithms | 1000+ |
| `enhanced_config.py` | Configuration management | 400+ |
| `enhanced_logger.py` | Logging and monitoring | 300+ |
| `enterprise_features.py` | Enterprise-specific features | 500+ |
| `temp_utils.py` | Cross-platform utilities | 200+ |

#### Performance Modules (Sprint 1)

| File | Purpose | Lines |
|------|---------|-------|
| `high_performance_hash.py` | xxHash3, BLAKE3, adaptive selection | 400+ |
| `advanced_dedup.py` | CDC, Bloom filters, LSH | 600+ |

#### CLI (`src/cli/`)

| File | Purpose |
|------|---------|
| `__init__.py` | CLI package initialization |
| `scan_command.py` | Scan command implementation |
| `config_command.py` | Configuration commands |
| `validate_command.py` | Validation commands |
| `deploy_command.py` | Deployment commands |
| `test_command.py` | Test commands |

#### GUI (`src/gui/`)

| File | Purpose |
|------|---------|
| `__init__.py` | GUI package initialization |
| `shared_gui.py` | Shared GUI components |
| `tkinter_gui.py` | Desktop GUI (Tkinter) |
| `web_gui.py` | Web-based GUI (Flask/FastAPI) |

### `tests/` - Testing

| File | Purpose |
|------|---------|
| `__init__.py` | Test package initialization |
| `test_core.py` | Core algorithm tests |
| `test_config.py` | Configuration tests |
| `test_cli.py` | CLI tests |
| `test_gui.py` | GUI tests |
| `test_advanced_dedup.py` | CDC, Bloom, LSH tests |
| `benchmark_performance.py` | Performance benchmarking |
| `test_windows.py` / `.bat` | Windows-specific tests |
| `test_linux.py` / `.sh` | Linux-specific tests |
| `verify_project.py` | Complete project verification |

### `examples/` - Usage Examples

| File | Purpose |
|------|---------|
| `basic_scan.py` | Simple duplicate scanning |
| `advanced_config.py` | Complex configuration examples |

**Future additions:**

- `partial_duplicates.py` - CDC usage
- `large_scale.py` - Large dataset handling
- `cloud_scan.py` - Cloud storage integration

### `scripts/` - Utilities

| File | Purpose |
|------|---------|
| `install.sh` / `.bat` | Installation scripts |
| `install.py` | Python-based installer |
| `deploy.py` | Deployment automation |
| `deploy_wsl_intel.*` | Intel WSL deployment (3 formats) |
| `apply-spec.py` | Apply specification changes |

### `config/` - Configuration

| File | Purpose |
|------|---------|
| `config.yaml` | Default configuration template |
| `config_intel.yaml` | Intel-specific settings (proxy, etc.) |

**Future additions:**

- `config.schema.json` - JSON schema validation
- `config.example.yaml` - Documented example

## 🎯 Design Principles

### 1. **Standard GitHub Layout**

- Follows community best practices
- Familiar to open-source contributors
- IDE-friendly structure

### 2. **Separation of Concerns**

- Source code in `src/`
- Tests in `tests/`
- Documentation in `docs/`
- Examples separate from core

### 3. **Documentation Consolidation**

- All `.md` files in `docs/` (except root-level essentials)
- Root README is concise entry point
- Deep docs in subdirectory

### 4. **Cross-Platform Support**

- Multiple script formats (.sh, .bat, .ps1)
- Platform-specific tests
- Cross-platform utilities in `temp_utils.py`

### 5. **Modular Architecture**

- Core algorithms in separate modules
- CLI and GUI as subpackages
- Easy to extend and maintain

## 🔄 Migration Notes

### Files Moved to `docs/`

The following files were moved from root to `docs/` for standard GitHub structure:

- `WORLD_CLASS_ROADMAP.md` → `docs/ROADMAP.md`
- `QUICK_START.md` → `docs/QUICK_START.md`
- `FILE_GUIDE.md` → `docs/FILE_GUIDE.md`
- `PHASE2_COMPLETE.md` → `docs/PHASE2_COMPLETE.md`
- `TRANSFORMATION_SUMMARY.md` → `docs/TRANSFORMATION_SUMMARY.md`
- `ENHANCEMENT_SUMMARY.md` → `docs/ENHANCEMENT_SUMMARY.md`

### Root-Level Files (Keep Minimal)

Essential files at root level:

- `README.md` - Project overview
- `LICENSE` - Legal
- `CONTRIBUTING.md` - Contribution guide
- `CODE_OF_CONDUCT.md` - Community guidelines
- `requirements.txt` - Dependencies
- `setup.py` - Installation
- Entry points: `dup-detector.py`, setup scripts

## 🚀 Future Structure Additions

### Sprint 2 (AI/ML)

```
src/ml/
├── __init__.py
├── content_categorizer.py
├── duplicate_predictor.py
├── similarity_detector.py
└── models/
```

### Sprint 3 (Cloud)

```
src/cloud/
├── __init__.py
├── s3_scanner.py
├── azure_scanner.py
├── gcs_scanner.py
└── distributed_processor.py
```

### Sprint 4 (Enterprise)

```
src/enterprise/
├── __init__.py
├── auth/
├── audit/
└── compliance/
```

### CI/CD

```
.github/workflows/
├── ci.yml
├── release.yml
├── benchmark.yml
└── security.yml
```

## 📊 Statistics

**Current Structure:**

- Total directories: 12
- Total files: 60+
- Source files: 20+
- Test files: 10+
- Documentation files: 20+
- Lines of code: 8,000+
- Lines of documentation: 15,000+

## 🤝 Contributing to Structure

When adding new files:

1. **Follow the structure**: Place files in appropriate directories
2. **Update this document**: Add new files to the tables above
3. **Update README**: If adding major features
4. **Add tests**: Every new source file needs tests
5. **Document**: Add docs for new features

## 📞 Questions?

See [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution guidelines or open a GitHub Discussion.
