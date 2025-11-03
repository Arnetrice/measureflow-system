#!/usr/bin/env python3
"""
Test that the application can connect to the database
"""

from src.core.database.measure_sheet_db import MeasureSheetDB
from src.core.database.customer_db import CustomerDB
from src.core.database.inventory_db import InventoryDB

def test_connections():
    """Test database connections from application modules"""
    try:
        print("\nTesting application database connections...\n")
        print("="*60)

        # Test MeasureSheetDB connection
        print("\n1. Testing MeasureSheetDB connection...")
        measure_db = MeasureSheetDB()
        if measure_db.test_connection():
            print("   SUCCESS: MeasureSheetDB connected!")
        else:
            print("   FAILED: MeasureSheetDB connection failed")
            return False

        # Test CustomerDB connection
        print("\n2. Testing CustomerDB connection...")
        customer_db = CustomerDB()
        if customer_db.test_connection():
            print("   SUCCESS: CustomerDB connected!")
        else:
            print("   FAILED: CustomerDB connection failed")
            return False

        # Test InventoryDB connection
        print("\n3. Testing InventoryDB connection...")
        inventory_db = InventoryDB()
        if inventory_db.test_connection():
            print("   SUCCESS: InventoryDB connected!")
        else:
            print("   FAILED: InventoryDB connection failed")
            return False

        print("\n" + "="*60)
        print("All application database connections successful!")
        print("="*60 + "\n")

        return True

    except Exception as e:
        print(f"\nError testing connections: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_connections()

    if success:
        print("\nYour database is ready!")
        print("\nNext steps:")
        print("1. Start your development server:")
        print("   uvicorn main:app --reload --port 8000")
        print("\n2. Deploy to Railway:")
        print("   git add .")
        print("   git commit -m 'Database recreated and schema initialized'")
        print("   git push")
        print("\n3. Access your application:")
        print("   Local: http://localhost:8000")
        print("   Railway: Check your Railway dashboard for the deployment URL")
    else:
        print("\nDatabase connection test failed.")
