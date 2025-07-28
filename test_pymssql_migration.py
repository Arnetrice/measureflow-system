#!/usr/bin/env python3
"""
Test script to verify pymssql migration
"""

import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_pymssql_import():
    """Test that pymssql can be imported"""
    try:
        import pymssql
        print("✅ pymssql imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Failed to import pymssql: {e}")
        return False

def test_windows_auth_pymssql():
    """Test pymssql with Windows Authentication"""
    try:
        import pymssql
        
        # Get connection parameters from environment
        database = os.getenv("DB_NAME", "STH_ERP")
        
        print(f"🔗 Testing pymssql with Windows Authentication")
        
        # Try pymssql connection with Windows Authentication
        # No user/password = Windows Authentication
        conn = pymssql.connect(
            server='localhost\\SQLEXPRESS',
            database=database
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT 1 as test")
        row = cursor.fetchone()
        
        if row and row[0] == 1:
            print("✅ Windows Authentication pymssql connection successful")
            conn.close()
            return True
        else:
            print("❌ Windows Authentication pymssql connection test failed")
            conn.close()
            return False
                
    except Exception as e:
        print(f"❌ Windows Authentication pymssql test failed: {e}")
        return False

def test_direct_pymssql():
    """Test direct pymssql connection"""
    try:
        import pymssql
        
        # Get connection parameters from environment
        database = os.getenv("DB_NAME", "STH_ERP")
        
        print(f"🔗 Testing direct pymssql connection to localhost\\SQLEXPRESS with Windows Auth")
        
        # Try direct pymssql connection with Windows Authentication
        conn = pymssql.connect(
            server='localhost\\SQLEXPRESS',
            database=database
            # No user/password = Windows Authentication
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT 1 as test")
        row = cursor.fetchone()
        
        if row and row[0] == 1:
            print("✅ Direct pymssql connection successful")
            conn.close()
            return True
        else:
            print("❌ Direct pymssql connection test failed")
            conn.close()
            return False
                
    except Exception as e:
        print(f"❌ Direct pymssql test failed: {e}")
        return False

def test_sqlalchemy_pymssql():
    """Test SQLAlchemy with pymssql dialect"""
    try:
        from sqlalchemy import create_engine, text
        
        # Get connection parameters from environment
        database = os.getenv("DB_NAME", "STH_ERP")
        
        # Use Windows Authentication with localhost
        connection_string = f"mssql+pymssql://@localhost/{database}"
        print(f"🔗 Testing connection string: {connection_string}")
        
        # Create engine
        engine = create_engine(connection_string)
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            if row and row[0] == 1:
                print("✅ SQLAlchemy + pymssql connection successful")
                return True
            else:
                print("❌ Connection test failed")
                return False
                
    except Exception as e:
        print(f"❌ SQLAlchemy + pymssql test failed: {e}")
        return False

def test_measure_sheet_db():
    """Test the updated MeasureSheetDB class"""
    try:
        from src.core.database.measure_sheet_db import MeasureSheetDB
        
        db = MeasureSheetDB()
        
        if db.test_connection():
            print("✅ MeasureSheetDB connection successful")
            
            # Test getting database stats
            stats = db.get_database_stats()
            print(f"📊 Database stats: {stats}")
            
            return True
        else:
            print("❌ MeasureSheetDB connection failed")
            return False
            
    except Exception as e:
        print(f"❌ MeasureSheetDB test failed: {e}")
        return False

def main():
    """Run all migration tests"""
    print("🧪 Testing pymssql Migration")
    print("=" * 40)
    
    tests = [
        ("pymssql Import", test_pymssql_import),
        ("Windows Auth pymssql", test_windows_auth_pymssql),
        ("Direct pymssql", test_direct_pymssql),
        ("SQLAlchemy + pymssql", test_sqlalchemy_pymssql),
        ("MeasureSheetDB", test_measure_sheet_db)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Testing: {test_name}")
        if test_func():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"📊 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Migration successful!")
    else:
        print("⚠️ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main() 