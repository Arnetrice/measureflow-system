from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Base class for all models
Base = declarative_base()

def get_connection_string():
    """Get database connection string from environment variables"""
    mysql_user = os.getenv("MYSQLUSER")
    mysql_password = os.getenv("MYSQLPASSWORD")
    mysql_host = os.getenv("MYSQLHOST")
    mysql_port = os.getenv("MYSQLPORT", "3306")
    mysql_database = os.getenv("MYSQLDATABASE", "SuiteMaster")
    
    # Using MySQL with PyMySQL
    return f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"

def get_engine():
    """Create SQLAlchemy engine"""
    return create_engine(get_connection_string(), echo=True)

def get_session():
    """Create a new database session"""
    engine = get_engine()
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()