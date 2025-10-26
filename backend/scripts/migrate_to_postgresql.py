#!/usr/bin/env python3
"""
Database migration script from SQLite to PostgreSQL
"""
import asyncio
import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import DatabaseMigration, DatabaseManager
from app.core.config import settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    """Main migration function"""
    try:
        logger.info("Starting database migration from SQLite to PostgreSQL")

        # Check if PostgreSQL is available
        if not await DatabaseManager.check_connection():
            logger.error("Cannot connect to PostgreSQL database")
            logger.error("Please ensure PostgreSQL is running and configured in .env")
            sys.exit(1)

        # Get SQLite database path
        sqlite_path = "test_bouncer.db"
        if not os.path.exists(sqlite_path):
            logger.error(f"SQLite database not found: {sqlite_path}")
            sys.exit(1)

        logger.info(f"Migrating from SQLite: {sqlite_path}")
        logger.info(f"Migrating to PostgreSQL: {settings.database_url}")

        # Confirm migration
        response = input("This will migrate data from SQLite to PostgreSQL. Continue? (y/N): ")
        if response.lower() != 'y':
            logger.info("Migration cancelled")
            return

        # Perform migration
        await DatabaseMigration.migrate_from_sqlite(sqlite_path)

        logger.info("Migration completed successfully!")
        logger.info("Please update your application to use PostgreSQL")

        # Show database info
        db_info = await DatabaseManager.get_database_info()
        logger.info(f"PostgreSQL database info: {db_info}")

    except Exception as e:
        logger.error(f"Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())