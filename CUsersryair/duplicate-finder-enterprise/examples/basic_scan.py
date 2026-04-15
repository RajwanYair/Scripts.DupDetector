"""
Example 1: Basic Duplicate Scan
This example shows the most basic usage of the Duplicate File Finder.
"""

import os
import sys
import tempfile
from pathlib import Path

# Add the src directory to the Python path
script_dir = Path(__file__).parent.parent
src_dir = script_dir / "src"
sys.path.insert(0, str(src_dir))

from dup_finder_enhanced import DuplicateFinder
from enhanced_config import ConfigManager
from temp_utils import TempDirManager

def create_sample_files():
    """Create some sample files for demonstration."""
    temp_mgr = TempDirManager(prefix="dup_example_", cleanup_on_exit=False)
    temp_dir = temp_mgr.get_temp_dir()
    print(f"Creating sample files in: {temp_dir}")
    
    # Create identical files
    content1 = "This is a sample file with some content.\n" * 100
    (temp_dir / "file1.txt").write_text(content1)
    (temp_dir / "copy1.txt").write_text(content1)
    
    # Create another set of identical files
    content2 = "Different content for another file.\n" * 50
    (temp_dir / "file2.txt").write_text(content2)
    (temp_dir / "copy2.txt").write_text(content2)
    
    # Create a unique file
    content3 = "This file is unique and has no duplicates.\n" * 25
    (temp_dir / "unique.txt").write_text(content3)
    
    print(f"Created {len(list(temp_dir.glob('*.txt')))} sample files")
    return temp_dir, temp_mgr

def main():
    print("Duplicate File Finder - Basic Example")
    print("=" * 40)
    
    # Create sample files using temp manager
    sample_dir, temp_mgr = create_sample_files()
    
    try:
        # Create a basic configuration with cross-platform temp support
        config_manager = ConfigManager()
        config = {
            'scan': {
                'root_directory': str(sample_dir),
                'recursive': True,
                'follow_symlinks': False,
                'min_file_size': 0
            },
            'processing': {
                'hash_algorithm': 'blake3',
                'chunk_size': 8192,
                'max_workers': 2
            },
            'output': {
                'show_progress': True,
                'verbosity': 'INFO',
                'reports': {
                    'json_file': str(sample_dir / 'duplicates_report.json')
                }
            },
            'temp': {
                'directory': None,  # Use cross-platform default
                'cleanup_on_exit': True
            },
            'cache': {
                'enabled': True,
                'location': None  # Use cross-platform cache directory
            }
        }
        
        # Initialize the duplicate finder
        print(f"\nScanning directory: {sample_dir}")
        duplicate_finder = DuplicateFinder()
        duplicate_finder.config = config
        
        # Run the complete process
        result = duplicate_finder.run()
        
        if result == 0:
            print("\nScan completed successfully!")
            print("Check the logs for detailed results.")
        else:
            print("Scan completed with errors.")
        
        # The application would have generated reports in the scan directory
        # For this demo, let's show a simple summary
        stats = getattr(duplicate_finder, 'stats', None)
        if stats:
            print(f"\nStatistics:")
            print(f"  - Files scanned: {getattr(stats, 'files_processed', 0)}")
            print(f"  - Duplicate groups: {getattr(stats, 'duplicate_groups', 0)}")
            print(f"  - Total duplicates: {getattr(stats, 'total_duplicates', 0)}")
        
    except Exception as e:
        print(f"Error during scan: {e}")
    finally:
        # Cleanup using temp manager
        temp_mgr.cleanup()
        print(f"\nCleaned up temporary directory: {sample_dir}")

if __name__ == "__main__":
    main()
