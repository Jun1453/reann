#!/usr/bin/env python3
"""
Script to initialize the seismic events database from the earthquake catalog.
This script creates the database schema and populates it with event information.
"""

import sys
import logging
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database import create_database_from_catalog
from config.settings import ensure_directories

def main():
    """Main function to initialize the database."""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    
    # Ensure directories exist
    logger.info("Creating project directories...")
    ensure_directories()
    
    # Paths
    catalog_path = Path("data/catalog/Igarashi2020_MOESM2_ESM.csv")
    
    if not catalog_path.exists():
        logger.error(f"Catalog file not found: {catalog_path}")
        logger.error("Please ensure the earthquake catalog CSV file is in the correct location.")
        return False
    
    try:
        logger.info("Initializing database from catalog...")
        db = create_database_from_catalog(catalog_path)
        
        # Get database info
        info = db.get_database_info()
        logger.info("Database created successfully!")
        logger.info(f"Database size: {info.get('database_size_mb', 0):.2f} MB")
        logger.info(f"Events count: {info.get('events_count', 0)}")
        logger.info(f"Sequences count: {info.get('sequences_count', 0)}")
        
        # Show download status summary
        download_status = info.get('download_status', {})
        if download_status:
            logger.info("Download status summary:")
            for status, count in download_status.items():
                logger.info(f"  {status}: {count}")
        
        db.close()
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
