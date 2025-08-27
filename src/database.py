"""
Database operations for the seismic repeating event search system.
Handles SQLite database initialization, data insertion, and queries.
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import pandas as pd
import numpy as np

from config.settings import DATABASE_PATH

logger = logging.getLogger(__name__)


class SeismicDatabase:
    """SQLite database manager for seismic events and features."""
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default from config.
        """
        self.db_path = db_path or DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = None
        
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        
    def connect(self):
        """Establish database connection."""
        try:
            self.connection = sqlite3.connect(str(self.db_path))
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            logger.info(f"Connected to database: {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
            
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("Database connection closed")
            
    def initialize_database(self, schema_path: Optional[Path] = None):
        """Initialize database with schema.
        
        Args:
            schema_path: Path to SQL schema file. If None, uses default from config.
        """
        if schema_path is None:
            schema_path = Path(__file__).parent.parent / "config" / "database_schema.sql"
            
        try:
            with open(schema_path, 'r') as f:
                schema = f.read()
                
            with self.connection:
                self.connection.executescript(schema)
                
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
            
    def insert_event(self, event_data: Dict[str, Any]) -> bool:
        """Insert a single earthquake event.
        
        Args:
            event_data: Dictionary containing event information
            
        Returns:
            True if successful, False otherwise
        """
        try:
            query = """
                INSERT OR REPLACE INTO events 
                (event_id, group_id, datetime, longitude, latitude, depth, 
                 magnitude, waveform_path, response_path, is_training, download_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            values = (
                event_data['event_id'],
                event_data['group_id'],
                event_data['datetime'],
                event_data['longitude'],
                event_data['latitude'],
                event_data['depth'],
                event_data.get('magnitude'),
                event_data.get('waveform_path'),
                event_data.get('response_path'),
                event_data['is_training'],
                event_data.get('download_status', 'pending')
            )
            
            with self.connection:
                self.connection.execute(query, values)
                
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert event {event_data.get('event_id')}: {e}")
            return False
            
    def insert_events_batch(self, events_data: List[Dict[str, Any]]) -> int:
        """Insert multiple events in a batch.
        
        Args:
            events_data: List of event dictionaries
            
        Returns:
            Number of successfully inserted events
        """
        if not events_data:
            return 0
            
        try:
            query = """
                INSERT OR REPLACE INTO events 
                (event_id, group_id, datetime, longitude, latitude, depth, 
                 magnitude, waveform_path, response_path, is_training, download_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            values_list = [
                (
                    event['event_id'],
                    event['group_id'],
                    event['datetime'],
                    event['longitude'],
                    event['latitude'],
                    event['depth'],
                    event.get('magnitude'),
                    event.get('waveform_path'),
                    event.get('response_path'),
                    event['is_training'],
                    event.get('download_status', 'pending')
                )
                for event in events_data
            ]
            
            with self.connection:
                self.connection.executemany(query, values_list)
                
            logger.info(f"Successfully inserted {len(events_data)} events")
            return len(events_data)
            
        except Exception as e:
            logger.error(f"Failed to insert events batch: {e}")
            return 0
            
    def insert_features(self, event_id: str, features_data: Dict[str, Any]) -> bool:
        """Insert extracted features for an event.
        
        Args:
            event_id: Event identifier
            features_data: Dictionary containing feature arrays and metadata
            
        Returns:
            True if successful, False otherwise
        """
        try:
            query = """
                INSERT OR REPLACE INTO features 
                (event_id, waveform_features, spatial_features, combined_features, 
                 feature_dimension, extraction_status, extraction_metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            
            # Serialize numpy arrays to bytes
            waveform_features = features_data.get('waveform_features')
            spatial_features = features_data.get('spatial_features')
            combined_features = features_data.get('combined_features')
            
            if waveform_features is not None:
                waveform_features = waveform_features.tobytes()
            if spatial_features is not None:
                spatial_features = spatial_features.tobytes()
            if combined_features is not None:
                combined_features = combined_features.tobytes()
                
            values = (
                event_id,
                waveform_features,
                spatial_features,
                combined_features,
                features_data.get('feature_dimension'),
                features_data.get('extraction_status', 'completed'),
                json.dumps(features_data.get('extraction_metadata', {}))
            )
            
            with self.connection:
                self.connection.execute(query, values)
                
            return True
            
        except Exception as e:
            logger.error(f"Failed to insert features for event {event_id}: {e}")
            return False
            
    def update_download_status(self, event_id: str, status: str) -> bool:
        """Update download status for an event.
        
        Args:
            event_id: Event identifier
            status: New download status
            
        Returns:
            True if successful, False otherwise
        """
        try:
            query = "UPDATE events SET download_status = ? WHERE event_id = ?"
            
            with self.connection:
                self.connection.execute(query, (status, event_id))
                
            return True
            
        except Exception as e:
            logger.error(f"Failed to update download status for event {event_id}: {e}")
            return False
            
    def get_events_by_group(self, group_id: int) -> List[Dict[str, Any]]:
        """Get all events belonging to a specific group.
        
        Args:
            group_id: Group identifier
            
        Returns:
            List of event dictionaries
        """
        try:
            query = "SELECT * FROM events WHERE group_id = ? ORDER BY datetime"
            
            cursor = self.connection.execute(query, (group_id,))
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get events for group {group_id}: {e}")
            return []
            
    def get_training_events(self) -> List[Dict[str, Any]]:
        """Get all training events.
        
        Returns:
            List of training event dictionaries
        """
        try:
            query = "SELECT * FROM events WHERE is_training = 1 ORDER BY datetime"
            
            cursor = self.connection.execute(query)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get training events: {e}")
            return []
            
    def get_validation_events(self) -> List[Dict[str, Any]]:
        """Get all validation events.
        
        Returns:
            List of validation event dictionaries
        """
        try:
            query = "SELECT * FROM events WHERE is_training = 0 ORDER BY datetime"
            
            cursor = self.connection.execute(query)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get validation events: {e}")
            return []
            
    def get_event_features(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Get extracted features for an event.
        
        Args:
            event_id: Event identifier
            
        Returns:
            Dictionary containing features and metadata, or None if not found
        """
        try:
            query = "SELECT * FROM features WHERE event_id = ?"
            
            cursor = self.connection.execute(query, (event_id,))
            row = cursor.fetchone()
            
            if row is None:
                return None
                
            features = dict(row)
            
            # Deserialize numpy arrays
            for key in ['waveform_features', 'spatial_features', 'combined_features']:
                if features[key] is not None:
                    features[key] = np.frombuffer(features[key])
                    
            return features
            
        except Exception as e:
            logger.error(f"Failed to get features for event {event_id}: {e}")
            return None
            
    def get_download_status_summary(self) -> Dict[str, int]:
        """Get summary of download status for all events.
        
        Returns:
            Dictionary with status counts
        """
        try:
            query = """
                SELECT download_status, COUNT(*) as count 
                FROM events 
                GROUP BY download_status
            """
            
            cursor = self.connection.execute(query)
            rows = cursor.fetchall()
            
            summary = {}
            for row in rows:
                summary[row['download_status']] = row['count']
                
            return summary
            
        except Exception as e:
            logger.error(f"Failed to get download status summary: {e}")
            return {}
            
    def get_sequence_summary(self) -> pd.DataFrame:
        """Get summary statistics for all sequences.
        
        Returns:
            DataFrame with sequence statistics
        """
        try:
            query = """
                SELECT * FROM sequence_summary 
                ORDER BY group_id
            """
            
            return pd.read_sql_query(query, self.connection)
            
        except Exception as e:
            logger.error(f"Failed to get sequence summary: {e}")
            return pd.DataFrame()
            
    def get_event_summary(self) -> pd.DataFrame:
        """Get summary information for all events.
        
        Returns:
            DataFrame with event summary information
        """
        try:
            query = """
                SELECT * FROM event_summary 
                ORDER BY datetime
            """
            
            return pd.read_sql_query(query, self.connection)
            
        except Exception as e:
            logger.error(f"Failed to get event summary: {e}")
            return pd.DataFrame()
            
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a custom SQL query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result dictionaries
        """
        try:
            cursor = self.connection.execute(query, params)
            rows = cursor.fetchall()
            
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            return []
            
    def get_database_info(self) -> Dict[str, Any]:
        """Get database information and statistics.
        
        Returns:
            Dictionary with database information
        """
        try:
            info = {}
            
            # Get table counts
            tables = ['events', 'features', 'sequences', 'hnsw_indices', 'query_results']
            for table in tables:
                cursor = self.connection.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                info[f"{table}_count"] = count
                
            # Get database size
            info['database_size_mb'] = self.db_path.stat().st_size / (1024 * 1024)
            
            # Get download status summary
            info['download_status'] = self.get_download_status_summary()
            
            return info
            
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {}


def create_database_from_catalog(catalog_path: Path, db_path: Optional[Path] = None) -> SeismicDatabase:
    """Create and populate database from earthquake catalog.
    
    Args:
        catalog_path: Path to earthquake catalog CSV file
        db_path: Path to database file
        
    Returns:
        Initialized SeismicDatabase instance
    """
    # Read catalog
    catalog = pd.read_csv(catalog_path)
    
    # Initialize database
    db = SeismicDatabase(db_path)
    db.connect()
    db.initialize_database()
    
    # Prepare events data
    events_data = []
    for _, row in catalog.iterrows():
        event_data = {
            'event_id': str(row['Date']).replace(' ', '').replace(':', '').replace('-', ''),
            'group_id': row['Group ID'],
            'datetime': str(row['Date']),
            'longitude': row['Longitude'],
            'latitude': row['Latitude'],
            'depth': row['Depth'],
            'magnitude': row.get('Magnitude'),
            'waveform_path': None,
            'response_path': None,
            'is_training': True,  # Will be updated later during split
            'download_status': 'pending'
        }
        events_data.append(event_data)
    
    # Insert events
    db.insert_events_batch(events_data)
    
    # Create sequence records
    for group_id in catalog['Group ID'].unique():
        group_events = catalog[catalog['Group ID'] == group_id]
        
        sequence_data = {
            'group_id': group_id,
            'event_count': len(group_events),
            'centroid_longitude': group_events['Longitude'].mean(),
            'centroid_latitude': group_events['Latitude'].mean(),
            'centroid_depth': group_events['Depth'].mean(),
            'spatial_bounds': json.dumps({
                'lon_min': group_events['Longitude'].min(),
                'lon_max': group_events['Longitude'].max(),
                'lat_min': group_events['Latitude'].min(),
                'lat_max': group_events['Latitude'].max(),
                'depth_min': group_events['Depth'].min(),
                'depth_max': group_events['Depth'].max()
            }),
            'magnitude_range': json.dumps({
                'min_mag': group_events['Magnitude'].min() if 'Magnitude' in group_events.columns else None,
                'max_mag': group_events['Magnitude'].max() if 'Magnitude' in group_events.columns else None
            }),
            'time_span': json.dumps({
                'start_time': str(group_events['Date'].min()),
                'end_time': str(group_events['Date'].max())
            })
        }
        
        # Insert sequence
        query = """
            INSERT OR REPLACE INTO sequences 
            (group_id, event_count, centroid_longitude, centroid_latitude, centroid_depth,
             spatial_bounds, magnitude_range, time_span)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        values = (
            sequence_data['group_id'],
            sequence_data['event_count'],
            sequence_data['centroid_longitude'],
            sequence_data['centroid_latitude'],
            sequence_data['centroid_depth'],
            sequence_data['spatial_bounds'],
            sequence_data['magnitude_range'],
            sequence_data['time_span']
        )
        
        with db.connection:
            db.connection.execute(query, values)
    
    logger.info(f"Database created successfully with {len(events_data)} events")
    return db


if __name__ == "__main__":
    # Test database creation
    import logging
    logging.basicConfig(level=logging.INFO)
    
    catalog_path = Path("data/catalog/Igarashi2020_MOESM2_ESM.csv")
    if catalog_path.exists():
        db = create_database_from_catalog(catalog_path)
        print("Database created successfully!")
        print(db.get_database_info())
        db.close()
    else:
        print(f"Catalog file not found: {catalog_path}")
