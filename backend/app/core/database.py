"""
Production-ready database configuration and connection management
"""
import os
import asyncpg
import sqlalchemy
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine, MetaData
from contextlib import asynccontextmanager
from typing import AsyncGenerator
import logging
from .config import settings

logger = logging.getLogger(__name__)

# SQLAlchemy Base for model definitions
Base = declarative_base()

# Database configuration
DATABASE_URL = settings.database_url
ASYNC_DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")

# Async engine for FastAPI
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=settings.debug,
    future=True,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=20,
    max_overflow=30,
    connect_args={
        "server_settings": {
            "application_name": settings.app_name,
            "timezone": "UTC"
        }
    }
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=True,
    autocommit=False
)

# Sync engine for migrations
sync_engine = create_engine(
    DATABASE_URL,
    echo=settings.debug,
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=10,
    max_overflow=20
)

class DatabaseManager:
    """Database connection and session management"""

    @staticmethod
    @asynccontextmanager
    async def get_session() -> AsyncGenerator[AsyncSession, None]:
        """Get async database session with error handling"""
        session = AsyncSessionLocal()
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()

    @staticmethod
    async def check_connection() -> bool:
        """Check database connectivity"""
        try:
            async with async_engine.begin() as conn:
                await conn.execute("SELECT 1")
            logger.info("Database connection successful")
            return True
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            return False

    @staticmethod
    async def create_tables():
        """Create all database tables"""
        try:
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise

    @staticmethod
    async def drop_tables():
        """Drop all database tables (use with caution)"""
        try:
            async with async_engine.begin() as conn:
                await conn.run_sync(Base.metadata.drop_all)
            logger.warning("All database tables dropped")
        except Exception as e:
            logger.error(f"Failed to drop tables: {e}")
            raise

    @staticmethod
    async def get_database_info() -> dict:
        """Get database information for monitoring"""
        try:
            async with async_engine.begin() as conn:
                # Get PostgreSQL version
                version_result = await conn.execute("SELECT version()")
                version = version_result.scalar()

                # Get database size
                size_result = await conn.execute("""
                    SELECT pg_size_pretty(pg_database_size(current_database()))
                """)
                size = size_result.scalar()

                # Get connection count
                conn_result = await conn.execute("""
                    SELECT count(*) FROM pg_stat_activity WHERE state = 'active'
                """)
                active_connections = conn_result.scalar()

                return {
                    "version": version,
                    "size": size,
                    "active_connections": active_connections,
                    "engine_pool_size": async_engine.pool.size(),
                    "engine_pool_checked_in": async_engine.pool.checkedin(),
                    "engine_pool_checked_out": async_engine.pool.checkedout()
                }

        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {"error": str(e)}

    @staticmethod
    async def close():
        """Close database connections"""
        try:
            await async_engine.dispose()
            logger.info("Database connections closed")
        except Exception as e:
            logger.error(f"Error closing database connections: {e}")

class DatabaseMigration:
    """Database migration management"""

    @staticmethod
    async def migrate_from_sqlite(sqlite_path: str = "test_bouncer.db"):
        """Migrate data from SQLite to PostgreSQL"""
        try:
            import sqlite3
            import asyncio

            logger.info(f"Starting migration from SQLite: {sqlite_path}")

            # Connect to SQLite
            sqlite_conn = sqlite3.connect(sqlite_path)
            sqlite_conn.row_factory = sqlite3.Row
            cursor = sqlite_conn.cursor()

            # Get all table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]

            # Migrate each table
            for table_name in tables:
                if table_name == 'sqlite_sequence':
                    continue

                await DatabaseMigration._migrate_table(cursor, table_name)

            sqlite_conn.close()
            logger.info("SQLite to PostgreSQL migration completed successfully")

        except Exception as e:
            logger.error(f"Migration failed: {e}")
            raise

    @staticmethod
    async def _migrate_table(sqlite_cursor, table_name: str):
        """Migrate a single table from SQLite to PostgreSQL"""
        try:
            # Get table structure
            sqlite_cursor.execute(f"PRAGMA table_info({table_name})")
            columns = sqlite_cursor.fetchall()

            # Get data
            sqlite_cursor.execute(f"SELECT * FROM {table_name}")
            rows = sqlite_cursor.fetchall()

            if not rows:
                logger.info(f"No data to migrate for table: {table_name}")
                return

            # Get column names
            column_names = [column[1] for column in columns]

            # Convert to list of dicts
            data = []
            for row in rows:
                row_dict = {}
                for i, column_name in enumerate(column_names):
                    value = row[i]
                    # Handle SQLite boolean conversion
                    if isinstance(value, int) and column_name.endswith('_active') or column_name.endswith('_verified'):
                        row_dict[column_name] = bool(value)
                    else:
                        row_dict[column_name] = value
                data.append(row_dict)

            # Insert into PostgreSQL
            async with DatabaseManager.get_session() as session:
                # Create table if not exists (basic schema)
                await DatabaseMigration._create_postgresql_table(session, table_name, columns)

                # Insert data
                for row_data in data:
                    try:
                        # Build insert statement
                        columns_str = ', '.join(row_data.keys())
                        placeholders = ', '.join([f':{key}' for key in row_data.keys()])
                        insert_sql = f"""
                            INSERT INTO {table_name} ({columns_str})
                            VALUES ({placeholders})
                            ON CONFLICT DO NOTHING
                        """
                        await session.execute(insert_sql, row_data)
                    except Exception as e:
                        logger.warning(f"Failed to insert row into {table_name}: {e}")

                await session.commit()

            logger.info(f"Migrated {len(data)} rows to table: {table_name}")

        except Exception as e:
            logger.error(f"Failed to migrate table {table_name}: {e}")
            raise

    @staticmethod
    async def _create_postgresql_table(session, table_name: str, columns: list):
        """Create PostgreSQL table based on SQLite schema"""
        try:
            # Map SQLite types to PostgreSQL types
            type_mapping = {
                'INTEGER': 'INTEGER',
                'TEXT': 'TEXT',
                'REAL': 'REAL',
                'BLOB': 'BYTEA'
            }

            # Build CREATE TABLE statement
            column_definitions = []
            primary_keys = []

            for column in columns:
                col_name = column[1]
                col_type = column[2]
                is_pk = column[5] == 1
                not_null = column[3] == 1

                pg_type = type_mapping.get(col_type.upper(), 'TEXT')
                col_def = f"{col_name} {pg_type}"

                if not_null and not is_pk:
                    col_def += " NOT NULL"

                if is_pk:
                    primary_keys.append(col_name)

                column_definitions.append(col_def)

            # Add primary key constraint
            if primary_keys:
                column_definitions.append(f"PRIMARY KEY ({', '.join(primary_keys)})")

            create_sql = f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    {', '.join(column_definitions)}
                )
            """

            await session.execute(create_sql)
            logger.info(f"Created table: {table_name}")

        except Exception as e:
            logger.error(f"Failed to create table {table_name}: {e}")
            raise

# Dependency for FastAPI
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database session"""
    async with DatabaseManager.get_session() as session:
        yield session

# Legacy compatibility
def get_sync_db():
    """Legacy sync database session for compatibility"""
    SessionLocal = sqlalchemy.orm.sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=sync_engine
    )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database health check
async def health_check() -> dict:
    """Database health check for monitoring"""
    try:
        is_connected = await DatabaseManager.check_connection()
        if is_connected:
            db_info = await DatabaseManager.get_database_info()
            return {
                "status": "healthy",
                "database": "postgresql",
                "connection": "active",
                "details": db_info
            }
        else:
            return {
                "status": "unhealthy",
                "database": "postgresql",
                "connection": "failed",
                "error": "Unable to connect to database"
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "postgresql",
            "connection": "error",
            "error": str(e)
        }

# Database initialization
async def init_database():
    """Initialize database with tables and basic data"""
    try:
        # Check connection
        if not await DatabaseManager.check_connection():
            raise Exception("Cannot connect to database")

        # Create tables
        await DatabaseManager.create_tables()

        # Create initial data if needed
        await create_initial_data()

        logger.info("Database initialized successfully")

    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

async def create_initial_data():
    """Create initial data for the application"""
    try:
        async with DatabaseManager.get_session() as session:
            # Create roles if they don't exist
            await session.execute("""
                INSERT INTO roles (id, name, description, created_at)
                VALUES
                    (1, 'admin', 'System administrator', CURRENT_TIMESTAMP),
                    (2, 'user', 'Regular user', CURRENT_TIMESTAMP),
                    (3, 'bouncer', 'Venue security staff', CURRENT_TIMESTAMP)
                ON CONFLICT (id) DO NOTHING
            """)

            await session.commit()
            logger.info("Initial data created successfully")

    except Exception as e:
        logger.error(f"Failed to create initial data: {e}")
        # Don't raise here - tables might not exist yet