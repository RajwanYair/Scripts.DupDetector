"""
Database Command Handler - Sprint 3
Universal Project Enhancement Framework v12.0.0

Handles the 'database' command for database management operations.
Provides CRUD operations, statistics, maintenance, and analytics for the persistent database.
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

import yaml


def handle_database(args, logger):
    """Handle the database command."""
    # Determine action
    if hasattr(args, "stats") and args.stats:
        return show_database_stats(args, logger)
    elif hasattr(args, "scans") and args.scans:
        return list_scans(args, logger)
    elif hasattr(args, "scan_id") and args.scan_id:
        return show_scan_details(args, logger)
    elif hasattr(args, "vacuum") and args.vacuum:
        return vacuum_database(args, logger)
    elif hasattr(args, "backup") and args.backup:
        return backup_database(args, logger)
    elif hasattr(args, "cleanup") and args.cleanup:
        return cleanup_old_scans(args, logger)
    elif hasattr(args, "export") and args.export:
        return export_data(args, logger)
    elif hasattr(args, "init") and args.init:
        return initialize_database(args, logger)
    else:
        # Default: show stats
        return show_database_stats(args, logger)


def get_database_manager(config_path: str, logger):
    """Get database manager instance."""
    try:
        # Add src to path
        src_path = Path(__file__).parent.parent
        sys.path.insert(0, str(src_path))
        
        from database_manager import DatabaseManager
        
        # Load configuration
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
        else:
            config = {}
        
        # Get database config
        db_config = config.get('database', {})
        
        if not db_config.get('enabled', True):
            logger.error("Database is disabled in configuration")
            return None
        
        db_type = db_config.get('type', 'sqlite')
        
        if db_type == 'sqlite':
            db_path = db_config.get('sqlite', {}).get('path', 'data/duplicates.db')
            return DatabaseManager(db_path=db_path, db_type='sqlite', logger=logger)
        elif db_type == 'postgresql':
            pg_config = db_config.get('postgresql', {})
            if not pg_config.get('enabled', False):
                logger.error("PostgreSQL is not enabled in configuration")
                return None
            
            postgres_config = {
                'host': pg_config.get('host', 'localhost'),
                'port': pg_config.get('port', 5432),
                'database': pg_config.get('database', 'duplicates'),
                'user': pg_config.get('user', 'postgres'),
                'password': pg_config.get('password')
            }
            return DatabaseManager(db_type='postgresql', postgres_config=postgres_config, logger=logger)
        else:
            logger.error(f"Unsupported database type: {db_type}")
            return None
            
    except ImportError as e:
        logger.error(f"Failed to import DatabaseManager: {e}")
        logger.error("Make sure src/database_manager.py exists")
        return None
    except Exception as e:
        logger.error(f"Error initializing database: {e}", exc_info=True)
        return None


def show_database_stats(args, logger):
    """Show database statistics."""
    logger.info("Fetching database statistics...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        stats = db.get_database_stats()
        
        print("\n" + "="*60)
        print("📊 DATABASE STATISTICS")
        print("="*60)
        
        print(f"\n📁 Scans:")
        print(f"  Total Scans:      {stats.get('total_scans', 0)}")
        print(f"  Completed:        {stats.get('completed_scans', 0)}")
        
        print(f"\n📄 Files:")
        print(f"  Active Files:     {stats.get('total_files', 0):,}")
        print(f"  Deleted Files:    {stats.get('deleted_files', 0):,}")
        
        print(f"\n🔗 Duplicate Groups:")
        print(f"  Total Groups:     {stats.get('total_groups', 0):,}")
        
        print(f"\n💾 Storage:")
        space_wasted = stats.get('total_duplicate_space', 0)
        space_gb = space_wasted / (1024**3)
        space_mb = space_wasted / (1024**2)
        if space_gb > 1:
            print(f"  Duplicate Space:  {space_gb:.2f} GB")
        else:
            print(f"  Duplicate Space:  {space_mb:.2f} MB")
        
        print(f"\n👤 User Actions:")
        actions = stats.get('user_actions', {})
        if actions:
            for action, count in actions.items():
                print(f"  {action.upper():15} {count:,}")
        else:
            print("  No actions recorded yet")
        
        print("\n" + "="*60)
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error getting database stats: {e}", exc_info=True)
        return 1


def list_scans(args, logger):
    """List recent scans."""
    logger.info("Listing recent scans...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        limit = getattr(args, 'limit', 10)
        scans = db.get_recent_scans(limit)
        
        print("\n" + "="*100)
        print(f"📋 RECENT SCANS (Last {limit})")
        print("="*100)
        
        if not scans:
            print("\n  No scans found in database.")
            print("\n" + "="*100)
            return 0
        
        print(f"\n{'ID':<5} {'Timestamp':<20} {'Status':<12} {'Type':<12} {'Files':<10} {'Groups':<8} {'Path':<30}")
        print("-"*100)
        
        for scan in scans:
            scan_id = scan.get('id', 0)
            timestamp = scan.get('timestamp', '')
            if isinstance(timestamp, str):
                timestamp = timestamp[:19]  # Truncate microseconds
            status = scan.get('status', 'unknown')
            scan_type = scan.get('scan_type', 'standard')
            total_files = scan.get('total_files', 0)
            groups = scan.get('duplicate_groups', 0)
            root_path = scan.get('root_path', '')
            if len(root_path) > 30:
                root_path = '...' + root_path[-27:]
            
            # Color code status
            status_icon = {
                'completed': '✅',
                'running': '⏳',
                'failed': '❌',
                'stopped': '⏹️'
            }.get(status, '❓')
            
            print(f"{scan_id:<5} {timestamp:<20} {status_icon} {status:<10} {scan_type:<12} {total_files:<10,} {groups:<8,} {root_path:<30}")
        
        print("\n" + "="*100)
        print(f"\nUse 'database --scan-id <ID>' to view detailed scan information")
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error listing scans: {e}", exc_info=True)
        return 1


def show_scan_details(args, logger):
    """Show detailed information about a specific scan."""
    scan_id = args.scan_id
    logger.info(f"Fetching scan details for scan {scan_id}...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        summary = db.get_scan_summary(scan_id)
        
        if not summary or not summary.get('scan'):
            print(f"\n❌ Scan {scan_id} not found in database")
            return 1
        
        scan = summary['scan']
        
        print("\n" + "="*80)
        print(f"📋 SCAN DETAILS - ID: {scan_id}")
        print("="*80)
        
        print(f"\n📅 Scan Information:")
        print(f"  Timestamp:        {scan.get('timestamp', 'N/A')}")
        print(f"  Status:           {scan.get('status', 'N/A')}")
        print(f"  Type:             {scan.get('scan_type', 'N/A')}")
        print(f"  Root Path:        {scan.get('root_path', 'N/A')}")
        
        duration = scan.get('duration_seconds')
        if duration:
            print(f"  Duration:         {duration:.2f} seconds")
        
        print(f"\n📊 Statistics:")
        print(f"  Total Files:      {scan.get('total_files', 0):,}")
        print(f"  Duplicate Groups: {scan.get('duplicate_groups', 0):,}")
        
        space = scan.get('space_wasted', 0)
        if space:
            space_gb = space / (1024**3)
            space_mb = space / (1024**2)
            if space_gb > 1:
                print(f"  Space Wasted:     {space_gb:.2f} GB")
            else:
                print(f"  Space Wasted:     {space_mb:.2f} MB")
        
        # Show groups if requested
        if hasattr(args, 'show_groups') and args.show_groups:
            groups = summary.get('groups', [])
            if groups:
                print(f"\n🔗 Duplicate Groups ({len(groups)}):")
                print("-"*80)
                
                for i, group_data in enumerate(groups[:10], 1):  # Show first 10
                    group = group_data['group']
                    files = group_data['files']
                    
                    print(f"\n  Group {i}:")
                    print(f"    Hash:       {group.get('hash', 'N/A')[:16]}...")
                    print(f"    Algorithm:  {group.get('hash_algorithm', 'N/A')}")
                    print(f"    Files:      {len(files)}")
                    print(f"    Type:       {group.get('content_type', 'unknown')}")
                    
                    # Show files
                    for file in files[:5]:  # Show first 5 files
                        path = file.get('path', 'N/A')
                        size = file.get('size', 0)
                        rec = file.get('recommendation', '')
                        
                        size_str = f"{size:,} bytes"
                        if size > 1024**2:
                            size_str = f"{size/(1024**2):.2f} MB"
                        
                        rec_icon = {'KEEP': '✅', 'DELETE': '🗑️', 'REVIEW': '👁️'}.get(rec, '')
                        print(f"      {rec_icon} {path} ({size_str})")
                
                if len(groups) > 10:
                    print(f"\n  ... and {len(groups) - 10} more groups")
        
        print("\n" + "="*80)
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error getting scan details: {e}", exc_info=True)
        return 1


def vacuum_database(args, logger):
    """Vacuum database to reclaim space."""
    logger.info("Vacuuming database...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        print("\n🔧 Vacuuming database...")
        db.vacuum()
        print("✅ Database vacuumed successfully")
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error vacuuming database: {e}", exc_info=True)
        return 1


def backup_database(args, logger):
    """Backup database."""
    backup_path = args.backup
    logger.info(f"Backing up database to {backup_path}...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        print(f"\n💾 Backing up database to {backup_path}...")
        db.backup(backup_path)
        print(f"✅ Database backed up successfully")
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error backing up database: {e}", exc_info=True)
        return 1


def cleanup_old_scans(args, logger):
    """Clean up old scans from database."""
    days = getattr(args, 'days', 30)
    logger.info(f"Cleaning up scans older than {days} days...")
    
    print(f"\n🧹 This feature will be implemented to clean scans older than {days} days")
    print("⚠️  Coming soon in Sprint 3 Phase 2")
    
    return 0


def export_data(args, logger):
    """Export database data to file."""
    output_path = args.export
    logger.info(f"Exporting database to {output_path}...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        # Export all scans and groups
        scans = db.get_recent_scans(limit=1000)  # Export up to 1000 scans
        stats = db.get_database_stats()
        
        export_data = {
            'export_timestamp': datetime.now().isoformat(),
            'statistics': stats,
            'scans': []
        }
        
        print(f"\n📤 Exporting {len(scans)} scans...")
        
        for scan in scans:
            scan_id = scan['id']
            summary = db.get_scan_summary(scan_id)
            export_data['scans'].append(summary)
        
        # Write to file
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        print(f"✅ Database exported to {output_path}")
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error exporting database: {e}", exc_info=True)
        return 1


def initialize_database(args, logger):
    """Initialize a new database."""
    logger.info("Initializing database...")
    
    db = get_database_manager(args.config, logger)
    if not db:
        return 1
    
    try:
        print("\n🔨 Database initialized successfully")
        print(f"   Type: {db.db_type}")
        if db.db_type == 'sqlite':
            print(f"   Path: {db.db_path}")
        
        # Show stats
        stats = db.get_database_stats()
        print(f"\n   Scans: {stats.get('total_scans', 0)}")
        print(f"   Files: {stats.get('total_files', 0)}")
        print(f"   Groups: {stats.get('total_groups', 0)}")
        
        db.close()
        return 0
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}", exc_info=True)
        return 1


def database_command(args):
    """Wrapper for handle_database to maintain compatibility."""
    import logging
    
    logger = logging.getLogger(__name__)
    return handle_database(args, logger)
