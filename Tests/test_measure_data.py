#!/usr/bin/env python3
"""
Test script for Measure Sheet database connection and data
Run this to verify the database connection and test the new measure sheet data
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import test_measure_sheet_db

if __name__ == "__main__":
    print("🚀 Testing STH_ERP Measure Sheet Database Connection")
    print("=" * 60)
    
    try:
        test_measure_sheet_db()
    except Exception as e:
        print(f"❌ Error running test: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure SQL Server is running")
        print("2. Verify database 'STH_ERP' exists")
        print("3. Check that pymssql is installed: pip install pymssql")
        print("4. Ensure SQL Server authentication is configured")
        print("5. Verify environment variables in .env file") 