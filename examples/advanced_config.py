"""
Example 2: Advanced Configuration Usage
This example demonstrates using external configuration files and advanced features.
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

def create_complex_sample_structure():
    """Create a more complex directory structure for demonstration."""
    temp_mgr = TempDirManager(prefix="dup_advanced_", cleanup_on_exit=False)
    temp_dir = temp_mgr.get_temp_dir()
    print(f"Creating complex sample structure in: {temp_dir}")
    
    # Create subdirectories
    (temp_dir / "documents").mkdir()
    (temp_dir / "images").mkdir()
    (temp_dir / "backup").mkdir()
    (temp_dir / "temp").mkdir()
    
    # Create duplicate documents
    doc_content = "Important document content.\n" * 200
    (temp_dir / "documents" / "report.txt").write_text(doc_content)
    (temp_dir / "backup" / "report_backup.txt").write_text(doc_content)
    (temp_dir / "temp" / "report_temp.txt").write_text(doc_content)
    
    # Create duplicate images (simulate with text)
    img_content = "FAKE_IMAGE_DATA" * 1000
    (temp_dir / "images" / "photo1.jpg").write_text(img_content)
    (temp_dir / "images" / "photo1_copy.jpg").write_text(img_content)
    
    # Create some unique files
    (temp_dir / "documents" / "unique1.txt").write_text("Unique content 1")
    (temp_dir / "documents" / "unique2.txt").write_text("Unique content 2")
    
    # Create small files that should be ignored
    (temp_dir / "temp" / "small1.txt").write_text("small")
    (temp_dir / "temp" / "small2.txt").write_text("small")
    
    print(f"Created complex directory structure with multiple file types")
    return temp_dir, temp_mgr

def main():
    print("Duplicate File Finder - Advanced Configuration Example")
    print("=" * 55)
    
    # Create sample structure
    sample_dir, temp_mgr = create_complex_sample_structure()
    
    try:
        # Create an advanced configuration
        config_manager = ConfigManager()
        config = {
            'scan': {
                'root_directory': str(sample_dir),
                'recursive': True,
                'follow_symlinks': False,
                'include_patterns': ['*.txt', '*.jpg', '*.png'],
                'exclude_patterns': ['*temp*', '*.tmp'],
                'min_file_size': 100,  # Ignore files smaller than 100 bytes
                'max_file_size': 10485760,  # 10 MB limit
                'exclude_directories': ['temp']
            },
            'processing': {
                'hash_algorithm': 'blake3',
                'chunk_size': 8192,
                'max_workers': 4,
                'memory_limit': 1073741824,  # 1 GB
                'verify_matches': True
            },
            'cache': {
                'enabled': True,
                'location': None,  # Use cross-platform cache directory
                'max_size': 104857600,  # 100 MB
                'compression': True
            },
            'output': {
                'format': 'detailed',
                'show_progress': True,
                'verbosity': 'INFO',
                'reports': {
                    'json_file': str(sample_dir / 'duplicates_report.json')
                },
                'group_by': 'size'
            },
            'temp': {
                'directory': None,  # Use cross-platform temp directory
                'cleanup_on_exit': True
            },
            'actions': {
                'safe_mode': True,
                'dry_run': True,
                'interactive': False
            },
            'filters': {
                'by_extension': ['.txt', '.jpg'],
                'by_size_range': {
                    'min': 100,
                    'max': 1048576  # 1 MB
                }
            },
            'performance': {
                'parallel_processing': True,
                'memory_efficient': True,
                'progress_update_interval': 10
            }
        }
        
        # Initialize the duplicate finder with advanced config
        print(f"\nScanning directory with advanced configuration: {sample_dir}")
        print("Configuration highlights:")
        print(f"  - Minimum file size: {config['scan']['min_file_size']} bytes")
        print(f"  - Excluded directories: {config['scan']['exclude_directories']}")
        print(f"  - Include patterns: {config['scan']['include_patterns']}")
        print(f"  - Hash algorithm: {config['processing']['hash_algorithm']}")
        print(f"  - Cache enabled: {config['cache']['enabled']}")
        print(f"  - Dry run mode: {config['actions']['dry_run']}")
        
        duplicate_finder = DuplicateFinder()
        duplicate_finder.config = config
        
        # Run the complete process
        result = duplicate_finder.run()
        
        # Display results
        print(f"\nAdvanced scan completed!")
        if result == 0:
            print("Scan completed successfully!")
            
            # Show statistics if available
            stats = getattr(duplicate_finder, 'stats', None)
            if stats:
                print(f"\nStatistics:")
                print(f"  - Files processed: {getattr(stats, 'files_processed', 0)}")
                print(f"  - Duplicate groups: {getattr(stats, 'duplicate_groups', 0)}")
                print(f"  - Total duplicates: {getattr(stats, 'total_duplicates', 0)}")
                print(f"  - Processing time: {getattr(stats, 'total_time', 0):.2f} seconds")
                
                # Calculate potential space savings
                total_size = getattr(stats, 'total_size_processed', 0)
                duplicate_size = getattr(stats, 'duplicate_size', 0)
                if duplicate_size > 0:
                    print(f"  - Potential space savings: {duplicate_size / 1024:.1f} KB")
            
            print(f"\nConfiguration highlights were applied:")
            print(f"  - Minimum file size filter: {config['scan']['min_file_size']} bytes")
            print(f"  - Excluded directories: {config['scan']['exclude_directories']}")
            print(f"  - File patterns: {config['scan']['include_patterns']}")
            print(f"  - Dry run mode: {config['actions']['dry_run']}")
        else:
            print("Scan completed with errors.")
        
        # Check if reports were generated
        report_file = config['output'].get('report_file')
        if report_file and Path(report_file).exists():
            print(f"\nDetailed report saved to: {report_file}")
        
        print("\nNote: This was a dry run - no files were actually modified.")
        
    except Exception as e:
        print(f"Error during advanced scan: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup using temp manager
        temp_mgr.cleanup()
        print(f"\nCleaned up temporary directory: {sample_dir}")

if __name__ == "__main__":
    main()
