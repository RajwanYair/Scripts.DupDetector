#!/usr/bin/env python3
"""
Duplicate File Finder - Main Entry Point

A comprehensive, cross-platform duplicate file finder with advanced features.
Production-ready version with organized module structure.

Author: Enhanced Version 2.0
Date: September 2025
License: MIT
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

# Import and run the main application
try:
    from dup_finder_enhanced import main
    
    if __name__ == '__main__':
        sys.exit(main())
        
except ImportError as e:
    print(f"Error importing duplicate finder modules: {e}")
    print("Please ensure all dependencies are installed:")
    print("Run: python setup.py --install")
    sys.exit(1)
except Exception as e:
    print(f"Error running duplicate finder: {e}")
    sys.exit(1)
