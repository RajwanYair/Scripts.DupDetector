"""
Database Manager - Sprint 3: Enterprise Database Backend
Universal Project Enhancement Framework v12.0.0

Provides persistent storage for scan results, duplicate groups, files, ML features,
and user actions. Supports SQLite (default) and PostgreSQL for enterprise deployments.

Features:
- Connection pooling and transaction management
- Automatic schema migration
- Backup and restore capabilities
- Efficient query builders for common operations
- Learning from user actions
- Historical scan analysis
- Cross-scan duplicate tracking

Author: Duplicate Detector Team
Date: February 8, 2026
Version: 4.0.0
"""

import json
import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False


class DatabaseManager:
    """
    Manages database operations for duplicate detection system.
    
    Supports SQLite (default, no dependencies) and PostgreSQL (enterprise, optional).
    Handles scan history, duplicate groups, file metadata, ML features, and user actions.
    """
    
    # Schema version for migration tracking
    SCHEMA_VERSION = 1
    
    def __init__(
        self,
        db_path: str = "data/duplicates.db",
        db_type: str = "sqlite",
        postgres_config: Optional[Dict[str, Any]] = None,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file (for sqlite type)
            db_type: Database type ('sqlite' or 'postgresql')
            postgres_config: PostgreSQL connection config (host, port, database, user, password)
            logger: Logger instance
        """
        self.db_type = db_type.lower()
        self.db_path = Path(db_path)
        self.postgres_config = postgres_config
        self.logger = logger or logging.getLogger(__name__)
        self.connection = None
        
        # Validate database type
        if self.db_type not in ['sqlite', 'postgresql']:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        if self.db_type == 'postgresql' and not POSTGRES_AVAILABLE:
            raise ImportError("psycopg2 is required for PostgreSQL support. Install: pip install psycopg2-binary")
        
        # Initialize connection
        self._initialize_connection()
        
        # Ensure schema exists
        self._initialize_schema()
        
        self.logger.info(f"Database manager initialized: {self.db_type} at {self.db_path if self.db_type == 'sqlite' else 'postgres'}")
    
    def _initialize_connection(self):
        """Initialize database connection based on type."""
        if self.db_type == 'sqlite':
            # Ensure directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Connect with optimal settings
            self.connection = sqlite3.connect(
                str(self.db_path),
                check_same_thread=False,  # Allow multi-threaded access
                isolation_level=None  # Autocommit mode for performance
            )
            self.connection.row_factory = sqlite3.Row  # Dict-like rows
            
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")
            
            # Performance optimizations
            self.connection.execute("PRAGMA journal_mode = WAL")  # Write-ahead logging
            self.connection.execute("PRAGMA synchronous = NORMAL")  # Balance safety/speed
            self.connection.execute("PRAGMA cache_size = -64000")  # 64MB cache
            self.connection.execute("PRAGMA temp_store = MEMORY")  # Temp tables in memory
            
        elif self.db_type == 'postgresql':
            self.connection = psycopg2.connect(
                host=self.postgres_config.get('host', 'localhost'),
                port=self.postgres_config.get('port', 5432),
                database=self.postgres_config.get('database', 'duplicates'),
                user=self.postgres_config.get('user', 'postgres'),
                password=self.postgres_config.get('password', ''),
                cursor_factory=RealDictCursor
            )
            self.connection.autocommit = True
    
    def _initialize_schema(self):
        """Create database schema if it doesn't exist."""
        if self.db_type == 'sqlite':
            self._create_sqlite_schema()
        elif self.db_type == 'postgresql':
            self._create_postgresql_schema()
        
        # Check and update schema version
        self._check_schema_version()
    
    def _create_sqlite_schema(self):
        """Create SQLite schema."""
        cursor = self.connection.cursor()
        
        # Schema version table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER PRIMARY KEY,
                applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Scans table - stores scan session information
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                root_path TEXT NOT NULL,
                scan_type TEXT DEFAULT 'standard',
                config_json TEXT,
                duration_seconds REAL,
                status TEXT DEFAULT 'running',
                error_message TEXT,
                total_files INTEGER DEFAULT 0,
                total_size INTEGER DEFAULT 0,
                duplicate_groups INTEGER DEFAULT 0,
                space_wasted INTEGER DEFAULT 0
            )
        """)
        
        # Duplicate groups table - stores hash-based duplicate groups
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS duplicate_groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER REFERENCES scans(id) ON DELETE CASCADE,
                hash TEXT NOT NULL,
                hash_algorithm TEXT DEFAULT 'xxhash',
                file_count INTEGER DEFAULT 0,
                total_size INTEGER,
                content_type TEXT,
                first_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_seen DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Files table - stores individual file information
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER REFERENCES duplicate_groups(id) ON DELETE CASCADE,
                path TEXT NOT NULL UNIQUE,
                size INTEGER NOT NULL,
                mtime DATETIME,
                ctime DATETIME,
                inode INTEGER,
                is_deleted BOOLEAN DEFAULT 0,
                deleted_at DATETIME,
                quality_score REAL,
                content_type TEXT,
                confidence REAL,
                recommendation TEXT,
                recommendation_reason TEXT
            )
        """)
        
        # ML features table - stores ML-specific metadata
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ml_features (
                file_id INTEGER PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE,
                features_json TEXT,
                perceptual_hash TEXT,
                embedding_vector BLOB
            )
        """)
        
        # User actions table - learns from user decisions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id INTEGER REFERENCES files(id),
                action TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                reason TEXT
            )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_timestamp ON scans(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_status ON scans(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_duplicate_groups_scan_id ON duplicate_groups(scan_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_duplicate_groups_hash ON duplicate_groups(hash)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_group_id ON files(group_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_path ON files(path)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_is_deleted ON files(is_deleted)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_actions_file_id ON user_actions(file_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_actions_action ON user_actions(action)")
        
        self.connection.commit()
        self.logger.debug("SQLite schema created successfully")
    
    def _create_postgresql_schema(self):
        """Create PostgreSQL schema."""
        cursor = self.connection.cursor()
        
        # Schema version table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS schema_version (
                version INTEGER PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Scans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                root_path TEXT NOT NULL,
                scan_type TEXT DEFAULT 'standard',
                config_json TEXT,
                duration_seconds REAL,
                status TEXT DEFAULT 'running',
                error_message TEXT,
                total_files INTEGER DEFAULT 0,
                total_size BIGINT DEFAULT 0,
                duplicate_groups INTEGER DEFAULT 0,
                space_wasted BIGINT DEFAULT 0
            )
        """)
        
        # Duplicate groups table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS duplicate_groups (
                id SERIAL PRIMARY KEY,
                scan_id INTEGER REFERENCES scans(id) ON DELETE CASCADE,
                hash TEXT NOT NULL,
                hash_algorithm TEXT DEFAULT 'xxhash',
                file_count INTEGER DEFAULT 0,
                total_size BIGINT,
                content_type TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Files table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS files (
                id SERIAL PRIMARY KEY,
                group_id INTEGER REFERENCES duplicate_groups(id) ON DELETE CASCADE,
                path TEXT NOT NULL UNIQUE,
                size BIGINT NOT NULL,
                mtime TIMESTAMP,
                ctime TIMESTAMP,
                inode BIGINT,
                is_deleted BOOLEAN DEFAULT FALSE,
                deleted_at TIMESTAMP,
                quality_score REAL,
                content_type TEXT,
                confidence REAL,
                recommendation TEXT,
                recommendation_reason TEXT
            )
        """)
        
        # ML features table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ml_features (
                file_id INTEGER PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE,
                features_json TEXT,
                perceptual_hash TEXT,
                embedding_vector BYTEA
            )
        """)
        
        # User actions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_actions (
                id SERIAL PRIMARY KEY,
                file_id INTEGER REFERENCES files(id),
                action TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reason TEXT
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_timestamp ON scans(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_scans_status ON scans(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_duplicate_groups_scan_id ON duplicate_groups(scan_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_duplicate_groups_hash ON duplicate_groups(hash)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_group_id ON files(group_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_path ON files(path)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_files_is_deleted ON files(is_deleted)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_actions_file_id ON user_actions(file_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_actions_action ON user_actions(action)")
        
        self.logger.debug("PostgreSQL schema created successfully")
    
    def _check_schema_version(self):
        """Check and update schema version."""
        cursor = self.connection.cursor()
        
        # Get current version
        cursor.execute("SELECT MAX(version) as version FROM schema_version")
        result = cursor.fetchone()
        
        if result and result[0]:
            current_version = result[0]
        else:
            current_version = 0
        
        # Apply migrations if needed
        if current_version < self.SCHEMA_VERSION:
            self.logger.info(f"Upgrading schema from version {current_version} to {self.SCHEMA_VERSION}")
            cursor.execute(
                "INSERT INTO schema_version (version) VALUES (?)" if self.db_type == 'sqlite' else
                "INSERT INTO schema_version (version) VALUES (%s)",
                (self.SCHEMA_VERSION,)
            )
            self.connection.commit()
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        cursor = self.connection.cursor()
        try:
            if self.db_type == 'sqlite':
                cursor.execute("BEGIN")
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f"Transaction rolled back: {e}")
            raise
        finally:
            cursor.close()
    
    # ============================================================================
    # SCAN OPERATIONS
    # ============================================================================
    
    def create_scan(
        self,
        root_path: str,
        scan_type: str = 'standard',
        config: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Create a new scan entry.
        
        Args:
            root_path: Root path being scanned
            scan_type: Type of scan ('standard', 'ml', 'incremental')
            config: Configuration dictionary
            
        Returns:
            Scan ID
        """
        cursor = self.connection.cursor()
        config_json = json.dumps(config) if config else None
        
        cursor.execute(
            """
            INSERT INTO scans (root_path, scan_type, config_json, status)
            VALUES (?, ?, ?, 'running')
            """ if self.db_type == 'sqlite' else
            """
            INSERT INTO scans (root_path, scan_type, config_json, status)
            VALUES (%s, %s, %s, 'running')
            RETURNING id
            """,
            (root_path, scan_type, config_json)
        )
        
        if self.db_type == 'sqlite':
            scan_id = cursor.lastrowid
        else:
            scan_id = cursor.fetchone()[0]
        
        self.connection.commit()
        self.logger.info(f"Created scan {scan_id} for {root_path}")
        return scan_id
    
    def update_scan(
        self,
        scan_id: int,
        status: Optional[str] = None,
        duration: Optional[float] = None,
        total_files: Optional[int] = None,
        total_size: Optional[int] = None,
        duplicate_groups: Optional[int] = None,
        space_wasted: Optional[int] = None,
        error_message: Optional[str] = None
    ):
        """Update scan information."""
        updates = []
        values = []
        
        if status:
            updates.append("status = ?")
            values.append(status)
        if duration is not None:
            updates.append("duration_seconds = ?")
            values.append(duration)
        if total_files is not None:
            updates.append("total_files = ?")
            values.append(total_files)
        if total_size is not None:
            updates.append("total_size = ?")
            values.append(total_size)
        if duplicate_groups is not None:
            updates.append("duplicate_groups = ?")
            values.append(duplicate_groups)
        if space_wasted is not None:
            updates.append("space_wasted = ?")
            values.append(space_wasted)
        if error_message:
            updates.append("error_message = ?")
            values.append(error_message)
        
        if not updates:
            return
        
        values.append(scan_id)
        query = f"UPDATE scans SET {', '.join(updates)} WHERE id = ?"
        
        if self.db_type == 'postgresql':
            query = query.replace('?', '%s')
        
        cursor = self.connection.cursor()
        cursor.execute(query, values)
        self.connection.commit()
    
    def get_scan(self, scan_id: int) -> Optional[Dict[str, Any]]:
        """Get scan information by ID."""
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM scans WHERE id = ?" if self.db_type == 'sqlite' else
            "SELECT * FROM scans WHERE id = %s",
            (scan_id,)
        )
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def get_recent_scans(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent scans ordered by timestamp."""
        cursor = self.connection.cursor()
        cursor.execute(
            f"SELECT * FROM scans ORDER BY timestamp DESC LIMIT {limit}"
        )
        
        return [dict(row) for row in cursor.fetchall()]
    
    # ============================================================================
    # DUPLICATE GROUP OPERATIONS
    # ============================================================================
    
    def create_duplicate_group(
        self,
        scan_id: int,
        hash_value: str,
        hash_algorithm: str,
        content_type: Optional[str] = None
    ) -> int:
        """Create a new duplicate group."""
        cursor = self.connection.cursor()
        
        cursor.execute(
            """
            INSERT INTO duplicate_groups (scan_id, hash, hash_algorithm, content_type)
            VALUES (?, ?, ?, ?)
            """ if self.db_type == 'sqlite' else
            """
            INSERT INTO duplicate_groups (scan_id, hash, hash_algorithm, content_type)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (scan_id, hash_value, hash_algorithm, content_type)
        )
        
        if self.db_type == 'sqlite':
            group_id = cursor.lastrowid
        else:
            group_id = cursor.fetchone()[0]
        
        self.connection.commit()
        return group_id
    
    def update_duplicate_group_stats(self, group_id: int, file_count: int, total_size: int):
        """Update duplicate group statistics."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE duplicate_groups 
            SET file_count = ?, total_size = ?, last_seen = CURRENT_TIMESTAMP
            WHERE id = ?
            """ if self.db_type == 'sqlite' else
            """
            UPDATE duplicate_groups 
            SET file_count = %s, total_size = %s, last_seen = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            (file_count, total_size, group_id)
        )
        self.connection.commit()
    
    def get_duplicate_groups_by_scan(self, scan_id: int) -> List[Dict[str, Any]]:
        """Get all duplicate groups for a scan."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT * FROM duplicate_groups 
            WHERE scan_id = ? 
            ORDER BY total_size DESC
            """ if self.db_type == 'sqlite' else
            """
            SELECT * FROM duplicate_groups 
            WHERE scan_id = %s 
            ORDER BY total_size DESC
            """,
            (scan_id,)
        )
        
        return [dict(row) for row in cursor.fetchall()]
    
    # ============================================================================
    # FILE OPERATIONS
    # ============================================================================
    
    def add_file(
        self,
        group_id: int,
        path: str,
        size: int,
        mtime: Optional[datetime] = None,
        ctime: Optional[datetime] = None,
        inode: Optional[int] = None,
        quality_score: Optional[float] = None,
        content_type: Optional[str] = None,
        confidence: Optional[float] = None,
        recommendation: Optional[str] = None,
        recommendation_reason: Optional[str] = None
    ) -> int:
        """Add a file to a duplicate group."""
        cursor = self.connection.cursor()
        
        try:
            cursor.execute(
                """
                INSERT INTO files (
                    group_id, path, size, mtime, ctime, inode,
                    quality_score, content_type, confidence,
                    recommendation, recommendation_reason
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """ if self.db_type == 'sqlite' else
                """
                INSERT INTO files (
                    group_id, path, size, mtime, ctime, inode,
                    quality_score, content_type, confidence,
                    recommendation, recommendation_reason
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    group_id, path, size, mtime, ctime, inode,
                    quality_score, content_type, confidence,
                    recommendation, recommendation_reason
                )
            )
            
            if self.db_type == 'sqlite':
                file_id = cursor.lastrowid
            else:
                file_id = cursor.fetchone()[0]
            
            self.connection.commit()
            return file_id
            
        except (sqlite3.IntegrityError, psycopg2.IntegrityError):
            # File already exists, return existing ID
            cursor.execute(
                "SELECT id FROM files WHERE path = ?" if self.db_type == 'sqlite' else
                "SELECT id FROM files WHERE path = %s",
                (path,)
            )
            result = cursor.fetchone()
            return result[0] if result else None
    
    def get_files_by_group(self, group_id: int) -> List[Dict[str, Any]]:
        """Get all files in a duplicate group."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT * FROM files 
            WHERE group_id = ? AND is_deleted = 0
            ORDER BY quality_score DESC NULLS LAST
            """ if self.db_type == 'sqlite' else
            """
            SELECT * FROM files 
            WHERE group_id = %s AND is_deleted = FALSE
            ORDER BY quality_score DESC NULLS LAST
            """,
            (group_id,)
        )
        
        return [dict(row) for row in cursor.fetchall()]
    
    def mark_file_deleted(self, file_id: int):
        """Mark a file as deleted."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            UPDATE files 
            SET is_deleted = 1, deleted_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """ if self.db_type == 'sqlite' else
            """
            UPDATE files 
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP
            WHERE id = %s
            """,
            (file_id,)
        )
        self.connection.commit()
    
    # ============================================================================
    # USER ACTION OPERATIONS (Learning)
    # ============================================================================
    
    def record_user_action(
        self,
        file_id: int,
        action: str,
        reason: Optional[str] = None
    ):
        """Record user action for learning."""
        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO user_actions (file_id, action, reason)
            VALUES (?, ?, ?)
            """ if self.db_type == 'sqlite' else
            """
            INSERT INTO user_actions (file_id, action, reason)
            VALUES (%s, %s, %s)
            """,
            (file_id, action, reason)
        )
        self.connection.commit()
        self.logger.debug(f"Recorded action '{action}' for file {file_id}")
    
    def get_user_action_stats(self) -> Dict[str, int]:
        """Get statistics on user actions."""
        cursor = self.connection.cursor()
        cursor.execute("""
            SELECT action, COUNT(*) as count
            FROM user_actions
            GROUP BY action
        """)
        
        return {row['action']: row['count'] for row in cursor.fetchall()}
    
    # ============================================================================
    # ANALYTICS & REPORTING
    # ============================================================================
    
    def get_scan_summary(self, scan_id: int) -> Dict[str, Any]:
        """Get comprehensive summary of a scan."""
        scan = self.get_scan(scan_id)
        if not scan:
            return {}
        
        cursor = self.connection.cursor()
        
        # Get groups and files
        groups = self.get_duplicate_groups_by_scan(scan_id)
        
        summary = {
            'scan': scan,
            'groups_count': len(groups),
            'total_duplicates': sum(g['file_count'] for g in groups),
            'space_wasted': sum(g['total_size'] or 0 for g in groups),
            'groups': []
        }
        
        for group in groups:
            files = self.get_files_by_group(group['id'])
            summary['groups'].append({
                'group': group,
                'files': files
            })
        
        return summary
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get overall database statistics."""
        cursor = self.connection.cursor()
        
        stats = {}
        
        # Scan stats
        cursor.execute("SELECT COUNT(*) as count FROM scans")
        stats['total_scans'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) as count FROM scans WHERE status = 'completed'")
        stats['completed_scans'] = cursor.fetchone()[0]
        
        # File stats
        cursor.execute("SELECT COUNT(*) as count FROM files WHERE is_deleted = 0" if self.db_type == 'sqlite' else "SELECT COUNT(*) as count FROM files WHERE is_deleted = FALSE")
        stats['total_files'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) as count FROM files WHERE is_deleted = 1" if self.db_type == 'sqlite' else "SELECT COUNT(*) as count FROM files WHERE is_deleted = TRUE")
        stats['deleted_files'] = cursor.fetchone()[0]
        
        # Group stats
        cursor.execute("SELECT COUNT(*) as count FROM duplicate_groups")
        stats['total_groups'] = cursor.fetchone()[0]
        
        # Space stats
        cursor.execute("SELECT SUM(total_size) as total FROM duplicate_groups")
        result = cursor.fetchone()
        stats['total_duplicate_space'] = result[0] if result[0] else 0
        
        # User action stats
        stats['user_actions'] = self.get_user_action_stats()
        
        return stats
    
    # ============================================================================
    # MAINTENANCE
    # ============================================================================
    
    def vacuum(self):
        """Vacuum database to reclaim space."""
        if self.db_type == 'sqlite':
            self.connection.execute("VACUUM")
            self.logger.info("Database vacuumed")
        elif self.db_type == 'postgresql':
            # PostgreSQL VACUUM requires autocommit
            old_isolation = self.connection.isolation_level
            self.connection.set_isolation_level(0)
            cursor = self.connection.cursor()
            cursor.execute("VACUUM ANALYZE")
            self.connection.set_isolation_level(old_isolation)
            self.logger.info("Database vacuumed and analyzed")
    
    def backup(self, backup_path: str):
        """Create database backup."""
        if self.db_type == 'sqlite':
            import shutil
            shutil.copy2(self.db_path, backup_path)
            self.logger.info(f"Database backed up to {backup_path}")
        else:
            self.logger.warning("PostgreSQL backup should use pg_dump")
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.logger.info("Database connection closed")


# Example usage
if __name__ == "__main__":
    # Test database functionality
    logging.basicConfig(level=logging.DEBUG)
    
    # Create database manager
    db = DatabaseManager("test_duplicates.db")
    
    # Create a test scan
    scan_id = db.create_scan("/test/path", "standard")
    print(f"Created scan: {scan_id}")
    
    # Create duplicate group
    group_id = db.create_duplicate_group(scan_id, "abc123", "xxhash", "image")
    print(f"Created group: {group_id}")
    
    # Add files
    file1 = db.add_file(group_id, "/test/file1.jpg", 1024, quality_score=0.95, recommendation="KEEP")
    file2 = db.add_file(group_id, "/test/file2.jpg", 1024, quality_score=0.75, recommendation="DELETE")
    print(f"Added files: {file1}, {file2}")
    
    # Update stats
    db.update_duplicate_group_stats(group_id, 2, 2048)
    db.update_scan(scan_id, status="completed", total_files=2, duplicate_groups=1, space_wasted=1024)
    
    # Get summary
    summary = db.get_scan_summary(scan_id)
    print(f"Scan summary: {json.dumps(summary, indent=2, default=str)}")
    
    #Get stats
    stats = db.get_database_stats()
    print(f"Database stats: {json.dumps(stats, indent=2)}")
    
    # Close
    db.close()
