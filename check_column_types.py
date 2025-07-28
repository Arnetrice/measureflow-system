#!/usr/bin/env python3
"""
Script to check the data types of project specification columns
"""

import sys
import os
from sqlalchemy import create_engine, text

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def check_column_types():
    """Check the data types of project specification columns"""
    
    try:
        # Initialize database connection
        db = MeasureSheetDB()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Connect to database using SQLAlchemy
        with db.engine.connect() as connection:
            # List of columns to check
            columns = [
                'glass_type', 'frame_color', 'glass_color', 'frame_type',
                'lift_scaffold', 'pool_screen', 'roof_access', 'finance'
            ]
            
            print("🔍 Checking column data types...")
            
            for column_name in columns:
                try:
                    result = connection.execute(text(f"""
                        SELECT DATA_TYPE, IS_NULLABLE, CHARACTER_MAXIMUM_LENGTH
                        FROM INFORMATION_SCHEMA.COLUMNS 
                        WHERE TABLE_NAME = 'MeasureSheets' 
                        AND COLUMN_NAME = '{column_name}'
                    """)).fetchone()
                    
                    if result:
                        data_type, is_nullable, max_length = result
                        print(f"   {column_name}: {data_type} (nullable: {is_nullable}, max_length: {max_length})")
                    else:
                        print(f"   {column_name}: Column not found")
                        
                except Exception as e:
                    print(f"❌ Error checking column {column_name}: {str(e)}")

if __name__ == "__main__":
    check_column_types() 