from .config import get_engine
import logging
from sqlalchemy import inspect, text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def inspect_database():
    """Inspect the existing database structure"""
    try:
        engine = get_engine()
        inspector = inspect(engine)
        
        # Test connection
        with engine.connect() as connection:
            logger.info("Successfully connected to database!")
            
            # Get all table names
            tables = inspector.get_table_names()
            logger.info(f"\nFound {len(tables)} tables:")
            
            # Inspect each table
            for table_name in tables:
                logger.info(f"\nTable: {table_name}")
                
                # Get columns
                columns = inspector.get_columns(table_name)
                logger.info("Columns:")
                for column in columns:
                    logger.info(f"  - {column['name']} ({column['type']})")
                
                # Get primary keys
                pks = inspector.get_pk_constraint(table_name)
                if pks['constrained_columns']:
                    logger.info(f"Primary Keys: {', '.join(pks['constrained_columns'])}")
                
                # Get foreign keys
                fks = inspector.get_foreign_keys(table_name)
                if fks:
                    logger.info("Foreign Keys:")
                    for fk in fks:
                        logger.info(f"  - {fk['constrained_columns']} -> {fk['referred_table']}.{fk['referred_columns']}")

            return True
    except Exception as e:
        logger.error(f"Error inspecting database: {str(e)}")
        return False

if __name__ == "__main__":
    logger.info("Inspecting database structure...")
    inspect_database() 