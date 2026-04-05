#!/usr/bin/env python3
"""
Database connection and configuration for Measureflow
Supports local MySQL and hosted (e.g. Railway) MySQL
"""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.pool import QueuePool
from dotenv import load_dotenv
import logging
from typing import Optional, Dict, Any
from contextlib import contextmanager, asynccontextmanager

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Base class for all models
Base = declarative_base()

class DatabaseManager:
    """Database connection manager for Measureflow"""
    
    def __init__(self):
        self.engine = None
        self.async_engine = None
        self.SessionLocal = None
        self.AsyncSessionLocal = None
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize database connection from MYSQL* environment variables"""
        try:
            # Get database configuration from environment variables
            mysql_user = os.getenv("MYSQLUSER")
            mysql_password = os.getenv("MYSQLPASSWORD", "")
            mysql_host = os.getenv("MYSQLHOST")
            mysql_port = os.getenv("MYSQLPORT", "3306")
            mysql_database = os.getenv("MYSQLDATABASE")
            
            # Validate required environment variables (password may be empty for local dev)
            if not mysql_user or not mysql_host or not mysql_database:
                logger.error("❌ Missing required MySQL database environment variables")
                logger.error("Required: MYSQLUSER, MYSQLHOST, MYSQLDATABASE (MYSQLPASSWORD optional if empty)")
                raise ValueError("Missing required MySQL database environment variables")
            
            # Create MySQL connection strings
            connection_string = f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"
            async_connection_string = f"mysql+aiomysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"
            
            logger.info(f"🔗 Connecting to MySQL database: {mysql_host}:{mysql_port}/{mysql_database}")
            
            # Create sync engine with connection pooling
            self.engine = create_engine(
                connection_string,
                echo=False,  # Set to True for SQL debugging
                poolclass=QueuePool,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            
            # Create async engine
            self.async_engine = create_async_engine(
                async_connection_string,
                echo=False,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            
            # Create session factories
            self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            self.AsyncSessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=self.async_engine)
            
            logger.info("✅ Database connection initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database connection: {e}")
            raise
    
    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                logger.info("✅ Database connection test successful")
                return True
        except Exception as e:
            logger.error(f"❌ Database connection test failed: {e}")
            return False
    
    @contextmanager
    def get_session(self):
        """Get database session with automatic cleanup"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"❌ Database session error: {e}")
            raise
        finally:
            session.close()
    
    @asynccontextmanager
    async def get_async_session(self):
        """Get async database session with automatic cleanup"""
        session = self.AsyncSessionLocal()
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Async database session error: {e}")
            raise
        finally:
            await session.close()
    
    def get_engine(self):
        """Get SQLAlchemy engine"""
        return self.engine
    
    def get_session_factory(self):
        """Get session factory"""
        return self.SessionLocal
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> Any:
        """Execute a raw SQL query"""
        try:
            with self.get_session() as session:
                result = session.execute(text(query), params or {})
                return result
        except Exception as e:
            logger.error(f"❌ Query execution failed: {e}")
            raise
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get database information"""
        try:
            with self.get_session() as session:
                # Get database name
                db_name_result = session.execute(text("SELECT DATABASE()"))
                db_name = db_name_result.scalar()
                
                # Get table count
                table_count_result = session.execute(text("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE()"))
                table_count = table_count_result.scalar()
                
                # Get database size
                size_result = session.execute(text("""
                    SELECT 
                        ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'DB Size in MB'
                    FROM information_schema.tables 
                    WHERE table_schema = DATABASE()
                """))
                db_size = size_result.scalar()
                
                return {
                    "database_name": db_name,
                    "table_count": table_count,
                    "database_size_mb": db_size,
                    "connection_status": "connected"
                }
        except Exception as e:
            logger.error(f"❌ Failed to get database info: {e}")
            return {"connection_status": "error", "error": str(e)}

# Global database manager instance (lazy initialization)
_db_manager_instance = None

def _get_db_manager():
    """Lazy initialization of database manager"""
    global _db_manager_instance
    if _db_manager_instance is None:
        _db_manager_instance = DatabaseManager()
    return _db_manager_instance

def initialize_db():
    """Explicit initialization function for FastAPI startup.
    Call this during FastAPI startup to initialize database connection."""
    _get_db_manager()
    logger.info("✅ Database manager initialized")

def __getattr__(name):
    """Module-level __getattr__ for lazy access to db_manager"""
    if name == 'db_manager':
        return _get_db_manager()
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

# Convenience functions
def get_db_session():
    """Get database session"""
    return _get_db_manager().get_session()

async def get_async_db_session():
    """Get async database session"""
    return _get_db_manager().get_async_session()

def get_db_engine():
    """Get database engine"""
    return _get_db_manager().get_engine()

def test_db_connection():
    """Test database connection"""
    return _get_db_manager().test_connection()

def get_database_info():
    """Get database information"""
    return _get_db_manager().get_database_info()

# Initialize database tables (for future use)
def create_tables():
    """Create all database tables"""
    try:
        Base.metadata.create_all(bind=_get_db_manager().engine)
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.error(f"❌ Failed to create database tables: {e}")
        raise

if __name__ == "__main__":
    # Test the database connection
    print("🔍 Testing Measureflow database connection...")
    
    if test_db_connection():
        print("✅ Database connection successful!")
        
        # Get database information
        db_info = get_database_info()
        print(f"📊 Database Info: {db_info}")
    else:
        print("❌ Database connection failed!")
        print("Please check your .env file and Railway database credentials") 