#!/usr/bin/env python3
"""
Test script to check the actual database schema
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
import pyodbc

def check_database_schema():
    """Check the actual column names in the database"""
    db = MeasureSheetDB()
    
    try:
        conn = pyodbc.connect(db.connection_string)
        cursor = conn.cursor()
        
        # Get column information for MeasureLines table
        cursor.execute("""
            SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = 'MeasureLines'
            ORDER BY ORDINAL_POSITION
        """)
        
        columns = cursor.fetchall()
        
        print("🔍 MeasureLines Table Schema:")
        print("=" * 50)
        for col in columns:
            print(f"  {col[0]} ({col[1]}) - Nullable: {col[2]}")
        
        # Check if the columns we're trying to update exist
        target_columns = ['width_final', 'height_final', 'final_quantity', 'final_notes']
        existing_columns = [col[0] for col in columns]
        
        print("\n🎯 Checking target columns:")
        for col in target_columns:
            if col in existing_columns:
                print(f"  ✅ {col} - EXISTS")
            else:
                print(f"  ❌ {col} - MISSING")
        
        # Check a sample line to see current data
        cursor.execute("SELECT TOP 1 * FROM MeasureLines")
        sample = cursor.fetchone()
        if sample:
            print(f"\n📋 Sample line data:")
            for i, col in enumerate([col[0] for col in columns]):
                print(f"  {col}: {sample[i]}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking schema: {str(e)}")

if __name__ == "__main__":
    check_database_schema() 