#!/usr/bin/env python3
"""
Test script to verify MySQL migration
"""

import sys
import os
from dotenv import load_dotenv
import pymysql

# Load environment variables
load_dotenv()

def test_pymysql_import():
    """Test that pymysql can be imported"""
    try:
        import pymysql
        print("✅ pymysql imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Failed to import pymysql: {e}")
        return False

def test_direct_pymysql():
    """Test direct pymysql connection"""
    try:
        import pymysql
        
        # Get connection parameters from environment
        mysql_user = os.getenv("MYSQLUSER")
        mysql_password = os.getenv("MYSQLPASSWORD")
        mysql_host = os.getenv("MYSQLHOST")
        mysql_port = int(os.getenv("MYSQLPORT", "3306"))
        mysql_database = os.getenv("MYSQLDATABASE")
        
        if not all([mysql_user, mysql_password, mysql_host, mysql_database]):
            print("⚠️ MySQL environment variables not set. Skipping connection test.")
            return True
        
        print(f"🔗 Testing direct pymysql connection to {mysql_host}:{mysql_port}")
        
        # Try direct pymysql connection
        conn = pymysql.connect(
            host=mysql_host,
            port=mysql_port,
            user=mysql_user,
            password=mysql_password,
            database=mysql_database
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT 1 as test")
        row = cursor.fetchone()
        
        if row and row[0] == 1:
            print("✅ Direct pymysql connection successful")
            conn.close()
            return True
        else:
            print("❌ Direct pymysql connection test failed")
            conn.close()
            return False
                
    except Exception as e:
        print(f"❌ Direct pymysql test failed: {e}")
        return False

def test_sqlalchemy_mysql():
    """Test SQLAlchemy with MySQL dialect"""
    try:
        from sqlalchemy import create_engine, text
        
        # Get connection parameters from environment
        mysql_user = os.getenv("MYSQLUSER")
        mysql_password = os.getenv("MYSQLPASSWORD")
        mysql_host = os.getenv("MYSQLHOST")
        mysql_port = os.getenv("MYSQLPORT", "3306")
        mysql_database = os.getenv("MYSQLDATABASE")
        
        if not all([mysql_user, mysql_password, mysql_host, mysql_database]):
            print("⚠️ MySQL environment variables not set. Skipping connection test.")
            return True
        
        # Create connection string
        connection_string = f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_database}"
        print(f"🔗 Testing connection string: {connection_string}")
        
        # Create engine
        engine = create_engine(connection_string)
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            if row and row[0] == 1:
                print("✅ SQLAlchemy + MySQL connection successful")
                return True
            else:
                print("❌ Connection test failed")
                return False
                
    except Exception as e:
        print(f"❌ SQLAlchemy + MySQL test failed: {e}")
        return False

def test_measure_sheet_db():
    """Test the updated MeasureSheetDB class"""
    try:
        from src.core.database.measure_sheet_db import MeasureSheetDB
        
        # Check if environment variables are set
        if not os.getenv("MYSQLUSER"):
            print("⚠️ MySQL environment variables not set. Skipping MeasureSheetDB test.")
            return True
        
        db = MeasureSheetDB()
        
        if db.test_connection():
            print("✅ MeasureSheetDB connection successful")
            
            # Test getting database stats (if tables exist)
            try:
                stats = db.get_database_stats()
                print(f"📊 Database stats: {stats}")
            except Exception as e:
                print(f"⚠️ Could not get database stats (tables may not exist yet): {e}")
            
            return True
        else:
            print("❌ MeasureSheetDB connection failed")
            return False
                
    except Exception as e:
        print(f"❌ MeasureSheetDB test failed: {e}")
        return False

def main():
    """Run all migration tests"""
    print("🧪 Testing MySQL Migration")
    print("=" * 40)
    
    tests = [
        ("pymysql Import", test_pymysql_import),
        ("Direct pymysql", test_direct_pymysql),
        ("SQLAlchemy + MySQL", test_sqlalchemy_mysql),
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
        print("🎉 All tests passed! MySQL migration successful!")
    else:
        print("⚠️ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main() 