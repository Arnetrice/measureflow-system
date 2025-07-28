#!/usr/bin/env python3
"""
Script to add project specification columns to the MeasureSheets table
"""

import pyodbc
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def add_project_spec_columns():
    """Add project specification columns to MeasureSheets table"""
    
    try:
        # Initialize database connection
        db = MeasureSheetDB()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Connect to database
        conn = pyodbc.connect(db.connection_string)
        cursor = conn.cursor()
        
        # List of columns to add
        columns = [
            ('glass_type', 'VARCHAR(50)'),
            ('frame_color', 'VARCHAR(50)'),
            ('glass_color', 'VARCHAR(50)'),
            ('frame_type', 'VARCHAR(50)'),
            ('lift_scaffold', 'VARCHAR(10)'),
            ('pool_screen', 'VARCHAR(10)'),
            ('roof_access', 'VARCHAR(10)'),
            ('finance', 'VARCHAR(50)')
        ]
        
        print("🔧 Adding project specification columns to MeasureSheets table...")
        
        for column_name, column_type in columns:
            try:
                # Check if column already exists
                cursor.execute(f"""
                    SELECT COUNT(*) 
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_NAME = 'MeasureSheets' 
                    AND COLUMN_NAME = '{column_name}'
                """)
                
                if cursor.fetchone()[0] == 0:
                    # Column doesn't exist, add it
                    cursor.execute(f"ALTER TABLE MeasureSheets ADD {column_name} {column_type}")
                    print(f"✅ Added column: {column_name}")
                else:
                    print(f"⚠️ Column already exists: {column_name}")
                    
            except Exception as e:
                print(f"❌ Error adding column {column_name}: {str(e)}")
        
        # Commit changes
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n✅ Project specification columns added successfully!")
        print("📊 The MeasureSheets table now includes project specifications")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_project_spec_columns() 