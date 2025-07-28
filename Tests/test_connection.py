from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def get_connection_string():
    """Get database connection string from environment variables"""
    database = "STH_ERP"
    
    # Using pymssql with Windows Authentication
    return f"mssql+pymssql://@localhost/{database}"

def test_connection():
    """Test database connection and list tables"""
    try:
        print("Attempting to connect to database...")
        conn_str = get_connection_string()
        print(f"Using connection string: {conn_str}")
        
        # Create engine
        engine = create_engine(conn_str)
        
        # Test connection and get table names
        with engine.connect() as connection:
            print("\nSuccessfully connected to database!")
            
            # Get all table names
            result = connection.execute(text("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE = 'BASE TABLE'"))
            tables = result.fetchall()
            
            print("\nFound tables:")
            for table in tables:
                print(f"- {table[0]}")
                
                # Get column information for each table
                columns = connection.execute(
                    text(f"""
                    SELECT COLUMN_NAME, DATA_TYPE, CHARACTER_MAXIMUM_LENGTH
                    FROM INFORMATION_SCHEMA.COLUMNS
                    WHERE TABLE_NAME = '{table[0]}'
                    ORDER BY ORDINAL_POSITION
                    """)
                ).fetchall()
                
                print("  Columns:")
                for col in columns:
                    col_type = f"{col[1]}"
                    if col[2]:  # if there's a length specification
                        col_type += f"({col[2]})"
                    print(f"    - {col[0]} ({col_type})")
                print()
                
        return True
    except Exception as e:
        print(f"\nError connecting to database: {str(e)}")
        print("Make sure SQL Server is running and the database exists.")
        return False

if __name__ == "__main__":
    test_connection() 