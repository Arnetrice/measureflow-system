#!/usr/bin/env python3
"""
Verify the database schema structure
"""

from src.core.database.db import db_manager
from sqlalchemy import text

def verify_schema():
    """Verify key tables have the correct structure"""
    try:
        print("\nVerifying database schema...\n")
        print("="*80)

        engine = db_manager.get_engine()
        with engine.connect() as connection:
            # Check customers table
            print("\n1. CUSTOMERS TABLE:")
            print("-" * 80)
            result = connection.execute(text("DESCRIBE customers"))
            for row in result:
                print(f"  {row[0]:30s} {row[1]:30s} {row[2]:10s}")

            # Check measure_sheets table
            print("\n2. MEASURE_SHEETS TABLE:")
            print("-" * 80)
            result = connection.execute(text("DESCRIBE measure_sheets"))
            count = 0
            for row in result:
                count += 1
                print(f"  {row[0]:40s} {row[1]:30s}")
            print(f"\n  Total columns: {count}")

            # Check measure_lines table
            print("\n3. MEASURE_LINES TABLE:")
            print("-" * 80)
            result = connection.execute(text("DESCRIBE measure_lines"))
            count = 0
            for row in result:
                count += 1
                print(f"  {row[0]:40s} {row[1]:30s}")
            print(f"\n  Total columns: {count}")

            # Check measure_sheet_status_history table
            print("\n4. MEASURE_SHEET_STATUS_HISTORY TABLE:")
            print("-" * 80)
            result = connection.execute(text("DESCRIBE measure_sheet_status_history"))
            for row in result:
                print(f"  {row[0]:30s} {row[1]:30s} {row[2]:10s}")

            print("\n" + "="*80)
            print("Schema verification completed!")
            print("="*80 + "\n")

            return True

    except Exception as e:
        print(f"\nError verifying schema: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    verify_schema()
