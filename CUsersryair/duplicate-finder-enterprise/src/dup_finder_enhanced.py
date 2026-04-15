#!/usr/bin/env python3
"""
Enhanced Duplicate File Finder

A comprehensive, cross-platform duplicate file finder with external configuration,
robust dependency checking, structured logging, and improved error handling.

Features:
- External YAML/JSON configuration
- Structured logging with multiple levels
- Robust error handling and recovery
- Cross-platform support (Windows/Linux/WSL)
- Memory-efficient processing
- Progress tracking and reporting
- Cloud storage support
- Multiple hashing algorithms
- Perceptual and fuzzy matching
- Safe file operations with backup
"""

# Version and metadata
__version__ = "2.0.0"
__author__ = "Enhanced Duplicate Finder Team"
__date__ = "2025-09-10"
__status__ = "Production"

import os
import sys
import json
import logging
import argparse
import platform
import traceback
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, asdict
from contextlib import contextmanager
import signal
import atexit
import tempfile
import shutil

# Import enhanced modules
from enhanced_config import ConfigManager
from enhanced_logger import LoggerManager
from temp_utils import TempDirManager, get_cache_dir, get_cross_platform_temp_dir
from enhanced_core import (
    DuplicateFinderCore,
    FileProcessor,
    HashManager,
    CacheManager,
    ReportGenerator,
    NotificationManager
)
from enterprise_features import EnterpriseManager, ErrorCollection

@dataclass
class ProcessingStats:
    """Statistics for tracking processing progress"""
    files_scanned: int = 0
    files_processed: int = 0
    files_skipped: int = 0
    files_errored: int = 0
    duplicate_groups: int = 0
    total_duplicates: int = 0
    bytes_processed: int = 0
    time_elapsed: float = 0.0
    memory_used: float = 0.0

class DuplicateFinder:
    """Main application class for the duplicate finder"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the duplicate finder with configuration"""
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.get_config()
        
        # Initialize logging
        self.logger_manager = LoggerManager(self.config.get('logging', {}))
        self.logger = self.logger_manager.get_logger('DuplicateFinder')
        
        # Initialize enterprise features
        self.enterprise_manager = None
        if self.config.get('enterprise', {}).get('enabled', False):
            self.enterprise_manager = EnterpriseManager(self.config.get('enterprise', {}))
            enterprise_success = self.enterprise_manager.initialize_enterprise_features()
            if enterprise_success:
                self.logger.info("Enterprise features initialized successfully")
            else:
                self.logger.warning("Enterprise features initialization completed with warnings")
        
        # Initialize temporary directory management
        temp_config = self.config.get('temp', {})
        self.temp_manager = TempDirManager(
            prefix=temp_config.get('prefix', 'dupfinder_'),
            cleanup_on_exit=temp_config.get('cleanup_on_exit', True)
        )
        
        # Initialize components
        self.cache_manager = CacheManager(self.config.get('cache', {}))
        self.hash_manager = HashManager(self.config.get('hashing', {}))
        self.file_processor = FileProcessor(self.config.get('performance', {}))
        self.report_generator = ReportGenerator(self.config.get('output', {}))
        self.notification_manager = NotificationManager(self.config.get('notifications', {}))
        
        # Core engine
        self.core = DuplicateFinderCore(
            config=self.config,
            cache_manager=self.cache_manager,
            hash_manager=self.hash_manager,
            file_processor=self.file_processor,
            logger=self.logger
        )
        
        # Processing statistics
        self.stats = ProcessingStats()
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        # Register cleanup functions
        atexit.register(self._cleanup)
        
        self.logger.info("Duplicate Finder initialized successfully")
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.warning(f"Received signal {signum}, shutting down gracefully...")
            self._cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _cleanup(self):
        """Cleanup resources on shutdown"""
        try:
            if hasattr(self, 'cache_manager'):
                self.cache_manager.close()
            if hasattr(self, 'temp_manager'):
                self.temp_manager.cleanup()
            if hasattr(self, 'logger'):
                self.logger.info("Duplicate Finder shutdown complete")
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    @contextmanager
    def _error_context(self, operation: str):
        """Context manager for error handling and logging"""
        try:
            self.logger.debug(f"Starting operation: {operation}")
            yield
            self.logger.debug(f"Completed operation: {operation}")
        except KeyboardInterrupt:
            self.logger.warning(f"Operation interrupted: {operation}")
            raise
        except Exception as e:
            self.logger.error(f"Error in operation '{operation}': {str(e)}")
            if self.config.get('logging', {}).get('level') == 'DEBUG':
                self.logger.debug(f"Traceback: {traceback.format_exc()}")
            raise
    
    def validate_configuration(self) -> bool:
        """Validate the current configuration"""
        try:
            with self._error_context("Configuration validation"):
                # Check required paths
                root_dir = Path(self.config['scan']['root_directory'])
                if not root_dir.exists():
                    self.logger.error(f"Root directory does not exist: {root_dir}")
                    return False
                
                # Check output directory permissions
                output_dir = Path(self.config['output']['reports'].get('json_file', 'report.json')).parent
                if not output_dir.exists():
                    output_dir.mkdir(parents=True, exist_ok=True)
                
                # Test write permissions
                test_file = output_dir / '.test_write'
                try:
                    test_file.write_text('test')
                    test_file.unlink()
                except Exception as e:
                    self.logger.error(f"Cannot write to output directory {output_dir}: {e}")
                    return False
                
                # Validate memory limits
                memory_limit = self.config.get('advanced', {}).get('memory_limit_mb', 1024)
                if memory_limit < 256:
                    self.logger.warning("Memory limit is very low, performance may be impacted")
                
                self.logger.info("Configuration validation passed")
                return True
                
        except Exception as e:
            self.logger.error(f"Configuration validation failed: {e}")
            return False
    
    def scan_files(self) -> List[Tuple[str, Path]]:
        """Scan for files to process"""
        with self._error_context("File scanning"):
            files = []
            scan_config = self.config['scan']
            root_dir = Path(scan_config['root_directory'])
            
            self.logger.info(f"Scanning files in: {root_dir}")
            
            # Get patterns
            exclude_patterns = scan_config.get('exclude_patterns', [])
            include_patterns = scan_config.get('include_patterns', [])
            follow_symlinks = scan_config.get('follow_symlinks', False)
            
            # Security checks
            security_config = self.config.get('security', {})
            max_path_length = security_config.get('max_path_length', 4096)
            validate_paths = security_config.get('validate_paths', True)
            blocked_extensions = security_config.get('blocked_extensions', [])
            allowed_extensions = security_config.get('allowed_extensions', [])
            
            def should_include_file(file_path: Path) -> bool:
                """Check if file should be included based on patterns and security"""
                try:
                    # Path length check
                    if validate_paths and len(str(file_path)) > max_path_length:
                        self.logger.debug(f"Skipping file with path too long: {file_path}")
                        return False
                    
                    # Extension checks
                    ext = file_path.suffix.lower()
                    if blocked_extensions and ext in blocked_extensions:
                        self.logger.debug(f"Skipping blocked extension: {file_path}")
                        return False
                    
                    if allowed_extensions and ext not in allowed_extensions:
                        self.logger.debug(f"Skipping non-allowed extension: {file_path}")
                        return False
                    
                    # Pattern checks
                    file_str = str(file_path)
                    
                    # Exclude patterns
                    for pattern in exclude_patterns:
                        if file_path.match(pattern):
                            return False
                    
                    # Include patterns (if specified, file must match at least one)
                    if include_patterns:
                        for pattern in include_patterns:
                            if file_path.match(pattern):
                                break
                        else:
                            return False
                    
                    return True
                    
                except Exception as e:
                    self.logger.debug(f"Error checking file {file_path}: {e}")
                    return False
            
            # Scan local files
            try:
                for file_path in root_dir.rglob('*'):
                    if file_path.is_file(follow_symlinks=follow_symlinks):
                        if should_include_file(file_path):
                            files.append(('local', file_path))
                            self.stats.files_scanned += 1
                        else:
                            self.stats.files_skipped += 1
                    
                    # Progress update
                    if self.stats.files_scanned % 1000 == 0:
                        self.logger.debug(f"Scanned {self.stats.files_scanned} files...")
                        
            except Exception as e:
                self.logger.error(f"Error scanning directory {root_dir}: {e}")
                raise
            
            # Scan cloud storage if enabled
            cloud_config = self.config.get('cloud', {})
            if cloud_config.get('enabled', False):
                cloud_files = self._scan_cloud_storage(cloud_config)
                files.extend(cloud_files)
            
            self.logger.info(f"Found {len(files)} files to process ({self.stats.files_skipped} skipped)")
            return files
    
    def _scan_cloud_storage(self, cloud_config: Dict) -> List[Tuple[str, str]]:
        """Scan cloud storage for files"""
        files = []
        
        # AWS S3
        aws_config = cloud_config.get('aws', {})
        if aws_config.get('bucket'):
            try:
                import boto3
                s3_files = self._scan_s3(aws_config)
                files.extend(s3_files)
                self.logger.info(f"Found {len(s3_files)} files in S3")
            except ImportError:
                self.logger.warning("boto3 not available, skipping S3 scan")
            except Exception as e:
                self.logger.error(f"Error scanning S3: {e}")
        
        # Azure Blob Storage
        azure_config = cloud_config.get('azure', {})
        if azure_config.get('container'):
            try:
                azure_files = self._scan_azure(azure_config)
                files.extend(azure_files)
                self.logger.info(f"Found {len(azure_files)} files in Azure")
            except ImportError:
                self.logger.warning("azure-storage-blob not available, skipping Azure scan")
            except Exception as e:
                self.logger.error(f"Error scanning Azure: {e}")
        
        # Google Cloud Storage
        gcs_config = cloud_config.get('gcs', {})
        if gcs_config.get('bucket'):
            try:
                gcs_files = self._scan_gcs(gcs_config)
                files.extend(gcs_files)
                self.logger.info(f"Found {len(gcs_files)} files in GCS")
            except ImportError:
                self.logger.warning("google-cloud-storage not available, skipping GCS scan")
            except Exception as e:
                self.logger.error(f"Error scanning GCS: {e}")
        
        return files
    
    def _scan_s3(self, aws_config: Dict) -> List[Tuple[str, str]]:
        """Scan AWS S3 bucket"""
        import boto3
        
        client = boto3.client(
            's3',
            region_name=aws_config.get('region', 'us-east-1'),
            aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY')
        )
        
        files = []
        bucket = aws_config['bucket']
        prefix = aws_config.get('prefix', '')
        
        paginator = client.get_paginator('list_objects_v2')
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            for obj in page.get('Contents', []):
                files.append(('s3', f"s3://{bucket}/{obj['Key']}"))
        
        return files
    
    def _scan_azure(self, azure_config: Dict) -> List[Tuple[str, str]]:
        """Scan Azure Blob Storage"""
        from azure.storage.blob import BlobServiceClient
        
        connection_string = (azure_config.get('connection_string') or 
                           os.environ.get('AZURE_STORAGE_CONNECTION_STRING'))
        
        if not connection_string:
            raise ValueError("Azure connection string not provided")
        
        client = BlobServiceClient.from_connection_string(connection_string)
        container = azure_config['container']
        prefix = azure_config.get('prefix', '')
        
        files = []
        container_client = client.get_container_client(container)
        
        for blob in container_client.list_blobs(name_starts_with=prefix):
            files.append(('azure', f"azure://{container}/{blob.name}"))
        
        return files
    
    def _scan_gcs(self, gcs_config: Dict) -> List[Tuple[str, str]]:
        """Scan Google Cloud Storage"""
        from google.cloud import storage
        
        credentials_path = gcs_config.get('credentials_path')
        if credentials_path:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
        
        client = storage.Client()
        bucket = client.bucket(gcs_config['bucket'])
        prefix = gcs_config.get('prefix', '')
        
        files = []
        for blob in bucket.list_blobs(prefix=prefix):
            files.append(('gcs', f"gcs://{gcs_config['bucket']}/{blob.name}"))
        
        return files
    
    def process_files(self, files: List[Tuple[str, Union[str, Path]]]) -> List[Dict]:
        """Process files to extract metadata and hashes"""
        with self._error_context("File processing"):
            self.logger.info(f"Processing {len(files)} files...")
            
            results = []
            
            # Use progress tracking if rich is available
            try:
                from rich.progress import Progress, BarColumn, TimeElapsedColumn, FileSizeColumn
                
                with Progress(
                    "[progress.description]{task.description}",
                    BarColumn(),
                    "[progress.percentage]{task.percentage:>3.0f}%",
                    TimeElapsedColumn(),
                    FileSizeColumn(),
                    refresh_per_second=4
                ) as progress:
                    task = progress.add_task("Processing files...", total=len(files))
                    
                    for file_entry in files:
                        try:
                            result = self.core.process_file(file_entry)
                            if result:
                                results.append(result)
                                self.stats.files_processed += 1
                                self.stats.bytes_processed += result.get('size', 0)
                            else:
                                self.stats.files_errored += 1
                            
                            progress.advance(task)
                            
                        except Exception as e:
                            self.logger.debug(f"Error processing {file_entry}: {e}")
                            self.stats.files_errored += 1
                            continue
                            
            except ImportError:
                # Fallback to simple progress reporting
                self.logger.info("Rich not available, using simple progress reporting")
                
                update_interval = self.config.get('advanced', {}).get('progress_update_interval', 100)
                
                for i, file_entry in enumerate(files, 1):
                    try:
                        result = self.core.process_file(file_entry)
                        if result:
                            results.append(result)
                            self.stats.files_processed += 1
                            self.stats.bytes_processed += result.get('size', 0)
                        else:
                            self.stats.files_errored += 1
                        
                        if i % update_interval == 0:
                            self.logger.info(f"Processed {i}/{len(files)} files...")
                            
                    except Exception as e:
                        self.logger.debug(f"Error processing {file_entry}: {e}")
                        self.stats.files_errored += 1
                        continue
            
            self.logger.info(f"Processing complete: {self.stats.files_processed} processed, "
                           f"{self.stats.files_errored} errors")
            return results
    
    def find_duplicates(self, file_results: List[Dict]) -> Dict[str, List[List[Dict]]]:
        """Find duplicate files using various methods"""
        with self._error_context("Duplicate detection"):
            self.logger.info("Finding duplicates...")
            
            duplicate_groups = {
                'exact': [],
                'perceptual': [],
                'fuzzy': []
            }
            
            # Exact duplicates (same hash)
            exact_groups = self.core.find_exact_duplicates(file_results)
            duplicate_groups['exact'] = exact_groups
            self.logger.info(f"Found {len(exact_groups)} exact duplicate groups")
            
            # Perceptual duplicates (for images/audio)
            if self.config.get('hashing', {}).get('use_perceptual', False):
                perceptual_groups = self.core.find_perceptual_duplicates(file_results)
                duplicate_groups['perceptual'] = perceptual_groups
                self.logger.info(f"Found {len(perceptual_groups)} perceptual duplicate groups")
            
            # Fuzzy duplicates (similar content)
            if self.config.get('hashing', {}).get('use_fuzzy', False):
                fuzzy_groups = self.core.find_fuzzy_duplicates(file_results)
                duplicate_groups['fuzzy'] = fuzzy_groups
                self.logger.info(f"Found {len(fuzzy_groups)} fuzzy duplicate groups")
            
            # Update statistics
            total_groups = sum(len(groups) for groups in duplicate_groups.values())
            total_duplicates = sum(len(group) for groups in duplicate_groups.values() for group in groups)
            
            self.stats.duplicate_groups = total_groups
            self.stats.total_duplicates = total_duplicates
            
            self.logger.info(f"Total: {total_groups} duplicate groups with {total_duplicates} files")
            return duplicate_groups
    
    def generate_reports(self, duplicate_groups: Dict[str, List[List[Dict]]]):
        """Generate output reports"""
        with self._error_context("Report generation"):
            self.logger.info("Generating reports...")
            
            # Generate all configured report formats
            report_paths = self.report_generator.generate_reports(
                duplicate_groups, 
                self.stats
            )
            
            for report_type, path in report_paths.items():
                self.logger.info(f"Generated {report_type} report: {path}")
            
            return report_paths
    
    def handle_duplicates(self, duplicate_groups: Dict[str, List[List[Dict]]]):
        """Handle duplicate files based on configuration"""
        output_config = self.config.get('output', {})
        
        if output_config.get('dry_run', False):
            self.logger.info("Dry run mode - no files will be deleted")
            return
        
        if output_config.get('interactive', False):
            self._interactive_deletion(duplicate_groups)
        elif output_config.get('generate_script', False):
            script_path = self._generate_removal_script(duplicate_groups)
            self.logger.info(f"Generated removal script: {script_path}")
        else:
            self._auto_delete_duplicates(duplicate_groups)
    
    def _interactive_deletion(self, duplicate_groups: Dict[str, List[List[Dict]]]):
        """Interactive duplicate deletion"""
        self.logger.info("Starting interactive deletion mode...")
        
        for group_type, groups in duplicate_groups.items():
            if not groups:
                continue
                
            print(f"\n=== {group_type.title()} Duplicates ===")
            
            for i, group in enumerate(groups, 1):
                print(f"\nGroup {i} ({len(group)} files):")
                for j, file_info in enumerate(group, 1):
                    size_mb = file_info.get('size', 0) / (1024 * 1024)
                    print(f"  [{j}] {file_info['path']} ({size_mb:.2f} MB)")
                
                try:
                    response = input("Delete which files? (numbers, 'skip', or 'all'): ").strip().lower()
                    
                    if response == 'skip':
                        continue
                    elif response == 'all':
                        indices = list(range(len(group)))
                    else:
                        indices = [int(x) - 1 for x in response.split(',') if x.strip().isdigit()]
                    
                    for idx in sorted(indices, reverse=True):
                        if 0 <= idx < len(group):
                            self._delete_file(group[idx])
                            
                except (ValueError, KeyboardInterrupt):
                    print("Skipping group...")
                    continue
    
    def _generate_removal_script(self, duplicate_groups: Dict[str, List[List[Dict]]]) -> str:
        """Generate a script to remove duplicates"""
        script_config = self.config.get('output', {}).get('removal_script', {})
        
        # Determine script filename
        if script_config.get('filename'):
            script_path = script_config['filename']
        else:
            is_windows = platform.system() == 'Windows'
            script_path = 'remove_duplicates.bat' if is_windows else 'remove_duplicates.sh'
        
        script_path = Path(script_path)
        
        # Generate script content
        is_windows = script_path.suffix.lower() == '.bat'
        lines = []
        
        if is_windows:
            lines.append('@echo off')
            lines.append('echo Removing duplicate files...')
        else:
            lines.append('#!/bin/bash')
            lines.append('set -e')
            lines.append('echo "Removing duplicate files..."')
        
        backup_enabled = script_config.get('backup_before_delete', True)
        
        for group_type, groups in duplicate_groups.items():
            if not groups:
                continue
                
            lines.append(f'\necho "Processing {group_type} duplicates..."')
            
            for group in groups:
                if len(group) < 2:
                    continue
                
                # Keep the first file, delete the rest
                files_to_delete = group[1:]
                
                for file_info in files_to_delete:
                    file_path = file_info['path']
                    
                    if backup_enabled:
                        backup_path = f"{file_path}.backup"
                        if is_windows:
                            lines.append(f'copy "{file_path}" "{backup_path}"')
                            lines.append(f'del "{file_path}"')
                        else:
                            lines.append(f'cp "{file_path}" "{backup_path}"')
                            lines.append(f'rm "{file_path}"')
                    else:
                        if is_windows:
                            lines.append(f'del "{file_path}"')
                        else:
                            lines.append(f'rm "{file_path}"')
        
        lines.append('\necho "Duplicate removal complete!"')
        
        # Write script
        script_content = '\n'.join(lines)
        script_path.write_text(script_content, encoding='utf-8')
        
        # Make executable on Unix systems
        if not is_windows:
            os.chmod(script_path, 0o755)
        
        return str(script_path)
    
    def _auto_delete_duplicates(self, duplicate_groups: Dict[str, List[List[Dict]]]):
        """Automatically delete duplicates (keep oldest file in each group)"""
        self.logger.info("Auto-deleting duplicates...")
        
        deleted_count = 0
        
        for group_type, groups in duplicate_groups.items():
            for group in groups:
                if len(group) < 2:
                    continue
                
                # Sort by modification time (keep oldest)
                group.sort(key=lambda x: x.get('mtime', 0))
                
                # Delete all but the first (oldest) file
                for file_info in group[1:]:
                    try:
                        self._delete_file(file_info)
                        deleted_count += 1
                    except Exception as e:
                        self.logger.error(f"Failed to delete {file_info['path']}: {e}")
        
        self.logger.info(f"Deleted {deleted_count} duplicate files")
    
    def _delete_file(self, file_info: Dict):
        """Safely delete a file"""
        file_path = Path(file_info['path'])
        
        try:
            use_trash = self.config.get('output', {}).get('use_trash', True)
            
            if use_trash:
                try:
                    import send2trash
                    send2trash.send2trash(str(file_path))
                    self.logger.debug(f"Moved to trash: {file_path}")
                except ImportError:
                    # Fallback to regular deletion
                    file_path.unlink()
                    self.logger.debug(f"Deleted: {file_path}")
            else:
                file_path.unlink()
                self.logger.debug(f"Deleted: {file_path}")
                
        except Exception as e:
            self.logger.error(f"Failed to delete {file_path}: {e}")
            raise
    
    def send_notifications(self, duplicate_groups: Dict[str, List[List[Dict]]], report_paths: Dict[str, str]):
        """Send notifications about the results"""
        try:
            self.notification_manager.send_notifications(
                duplicate_groups=duplicate_groups,
                stats=self.stats,
                report_paths=report_paths
            )
        except Exception as e:
            self.logger.error(f"Failed to send notifications: {e}")
    
    def run(self) -> int:
        """Main execution method"""
        try:
            self.logger.info("Starting duplicate file finder...")
            
            # Validate configuration
            if not self.validate_configuration():
                return 1
            
            # Scan for files
            files = self.scan_files()
            if not files:
                self.logger.warning("No files found to process")
                return 0
            
            # Process files
            file_results = self.process_files(files)
            if not file_results:
                self.logger.warning("No files could be processed")
                return 0
            
            # Find duplicates
            duplicate_groups = self.find_duplicates(file_results)
            
            # Generate reports
            report_paths = self.generate_reports(duplicate_groups)
            
            # Handle duplicates
            self.handle_duplicates(duplicate_groups)
            
            # Send notifications
            self.send_notifications(duplicate_groups, report_paths)
            
            self.logger.info("Duplicate finder completed successfully")
            return 0
            
        except KeyboardInterrupt:
            self.logger.warning("Operation cancelled by user")
            return 1
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            if self.config.get('logging', {}).get('level') == 'DEBUG':
                self.logger.debug(f"Traceback: {traceback.format_exc()}")
            return 1

def create_argument_parser() -> argparse.ArgumentParser:
    """Create command line argument parser"""
    parser = argparse.ArgumentParser(
        description="Enhanced Duplicate File Finder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python dup_finder_enhanced.py --config config.yaml
  python dup_finder_enhanced.py --root /data --dry-run
  python dup_finder_enhanced.py --interactive --verbose
        """
    )
    
    # Configuration
    parser.add_argument('-c', '--config', 
                       help='Configuration file (YAML/JSON)')
    parser.add_argument('-r', '--root',
                       help='Root directory to scan')
    
    # Output options
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be done without making changes')
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='Interactive mode for file deletion')
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Verbose logging output')
    parser.add_argument('--debug', action='store_true',
                       help='Debug logging output')
    
    # Performance options
    parser.add_argument('--jobs', type=int,
                       help='Number of worker processes')
    parser.add_argument('--use-gpu', action='store_true',
                       help='Use GPU acceleration if available')
    
    # Feature toggles
    parser.add_argument('--no-perceptual', action='store_true',
                       help='Disable perceptual hashing')
    parser.add_argument('--no-fuzzy', action='store_true',
                       help='Disable fuzzy matching')
    parser.add_argument('--no-cache', action='store_true',
                       help='Disable caching')
    
    # Cloud options
    parser.add_argument('--aws-bucket',
                       help='AWS S3 bucket to scan')
    parser.add_argument('--azure-container',
                       help='Azure container to scan')
    parser.add_argument('--gcs-bucket',
                       help='Google Cloud Storage bucket to scan')
    
    return parser

def main():
    """Main entry point"""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    try:
        # Initialize the duplicate finder
        finder = DuplicateFinder(config_path=args.config)
        
        # Apply command line overrides
        if args.root:
            finder.config['scan']['root_directory'] = args.root
        if args.dry_run:
            finder.config['output']['dry_run'] = True
        if args.interactive:
            finder.config['output']['interactive'] = True
        if args.verbose:
            finder.config['logging']['level'] = 'DEBUG' if args.debug else 'INFO'
        if args.jobs:
            finder.config['performance']['max_workers'] = args.jobs
        if args.use_gpu:
            finder.config['performance']['use_gpu'] = True
        if args.no_perceptual:
            finder.config['hashing']['use_perceptual'] = False
        if args.no_fuzzy:
            finder.config['hashing']['use_fuzzy'] = False
        if args.no_cache:
            finder.config['cache']['enabled'] = False
        
        # Cloud overrides
        if args.aws_bucket:
            finder.config['cloud']['enabled'] = True
            finder.config['cloud']['aws']['bucket'] = args.aws_bucket
        if args.azure_container:
            finder.config['cloud']['enabled'] = True
            finder.config['cloud']['azure']['container'] = args.azure_container
        if args.gcs_bucket:
            finder.config['cloud']['enabled'] = True
            finder.config['cloud']['gcs']['bucket'] = args.gcs_bucket
        
        # Reconfigure logger with new settings
        finder.logger_manager.configure(finder.config.get('logging', {}))
        
        # Run the duplicate finder
        return finder.run()
        
    except Exception as e:
        print(f"Error initializing duplicate finder: {e}", file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
