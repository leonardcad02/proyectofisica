# -*- coding: utf-8 -*-
"""
Database Service - Handles all database operations.
Implements Repository Pattern for data access.
"""
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import List, Optional, Dict, Any

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.constants import APP_CONFIG


class DatabaseError(Exception):
    """Exception raised for database operation errors."""
    pass


class SuperconductorRepository:
    """
    Repository for superconductor sample data.
    
    Provides a clean interface for database operations following
    the Repository Pattern for better testability and separation of concerns.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the repository.
        
        Args:
            db_path: Path to SQLite database. Uses default if not provided.
        """
        self._db_path = db_path or APP_CONFIG.DATABASE_PATH
        self._ensure_database_exists()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self._db_path)
        try:
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            raise DatabaseError(f"Database error: {str(e)}") from e
        finally:
            conn.close()
    
    def _ensure_database_exists(self):
        """Create database and tables if they don't exist."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS abovetco (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Muestra TEXT NOT NULL,
            Tc REAL,
            Tirr REAL,
            Tco REAL,
            Dimensionalidad REAL,
            Asl REAL,
            Bld REAL,
            Longitudab REAL,
            Longitudc REAL,
            Gamma REAL,
            Fecha TEXT
        )
        """
        
        # Ensure directory exists
        db_dir = Path(self._db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
        
        with self._get_connection() as conn:
            conn.execute(create_table_sql)
    
    def save_sample(self, sample_data: Dict[str, Any]) -> int:
        """
        Save a superconductor sample to the database.
        
        Args:
            sample_data: Dictionary with sample properties
            
        Returns:
            ID of the inserted record
        """
        insert_sql = """
        INSERT INTO abovetco 
        (Muestra, Tc, Tirr, Tco, Dimensionalidad, Asl, Bld, Longitudab, Longitudc, Gamma, Fecha)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        values = (
            sample_data.get('sample_name', ''),
            sample_data.get('tc', 0),
            sample_data.get('tirr', 0),
            sample_data.get('tco', 0),
            sample_data.get('dimensionality', 0),
            sample_data.get('asl', 0),
            sample_data.get('bld', 0),
            sample_data.get('coherence_ab', 0),
            sample_data.get('coherence_c', 0),
            sample_data.get('gamma', 0),
            sample_data.get('date', '')
        )
        
        with self._get_connection() as conn:
            cursor = conn.execute(insert_sql, values)
            return cursor.lastrowid
    
    def get_all_samples(self) -> List[Dict[str, Any]]:
        """
        Retrieve all superconductor samples from the database.
        
        Returns:
            List of sample dictionaries
        """
        select_sql = """
        SELECT Muestra, Tc, Tirr, Tco, Dimensionalidad, Asl, Bld, 
               Longitudab, Longitudc, Gamma, Fecha
        FROM abovetco
        ORDER BY Fecha DESC
        """
        
        with self._get_connection() as conn:
            cursor = conn.execute(select_sql)
            rows = cursor.fetchall()
            
            return [
                {
                    'sample_name': row[0],
                    'tc': row[1],
                    'tirr': row[2],
                    'tco': row[3],
                    'dimensionality': row[4],
                    'asl': row[5],
                    'bld': row[6],
                    'coherence_ab': row[7],
                    'coherence_c': row[8],
                    'gamma': row[9],
                    'date': row[10]
                }
                for row in rows
            ]
    
    def get_sample_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a sample by name.
        
        Args:
            name: Sample name to search for
            
        Returns:
            Sample dictionary or None if not found
        """
        select_sql = """
        SELECT Muestra, Tc, Tirr, Tco, Dimensionalidad, Asl, Bld, 
               Longitudab, Longitudc, Gamma, Fecha
        FROM abovetco
        WHERE Muestra = ?
        """
        
        with self._get_connection() as conn:
            cursor = conn.execute(select_sql, (name,))
            row = cursor.fetchone()
            
            if row:
                return {
                    'sample_name': row[0],
                    'tc': row[1],
                    'tirr': row[2],
                    'tco': row[3],
                    'dimensionality': row[4],
                    'asl': row[5],
                    'bld': row[6],
                    'coherence_ab': row[7],
                    'coherence_c': row[8],
                    'gamma': row[9],
                    'date': row[10]
                }
            return None
    
    def delete_sample(self, sample_name: str) -> bool:
        """
        Delete a sample from the database.
        
        Args:
            sample_name: Name of the sample to delete
            
        Returns:
            True if deleted, False if not found
        """
        delete_sql = "DELETE FROM abovetco WHERE Muestra = ?"
        
        with self._get_connection() as conn:
            cursor = conn.execute(delete_sql, (sample_name,))
            return cursor.rowcount > 0
