#!/usr/bin/env python3
"""
Check if materials and product_lines tables are actually being used
"""

from src.core.database.db import db_manager
from sqlalchemy import text

def check_tables():
    try:
        print("\n" + "="*60)
        print("Checking materials and product_lines tables")
        print("="*60 + "\n")

        engine = db_manager.get_engine()
        with engine.connect() as connection:
            # Check product_lines structure
            print("1. PRODUCT_LINES TABLE STRUCTURE:")
            print("-" * 60)
            result = connection.execute(text("DESCRIBE product_lines"))
            for row in result:
                print(f"  {row[0]:25s} {row[1]:25s}")

            # Check if product_lines has any data
            result = connection.execute(text("SELECT COUNT(*) FROM product_lines"))
            count = result.fetchone()[0]
            print(f"\n  Rows in product_lines: {count}")

            # Check materials structure
            print("\n2. MATERIALS TABLE STRUCTURE:")
            print("-" * 60)
            result = connection.execute(text("DESCRIBE materials"))
            for row in result:
                print(f"  {row[0]:25s} {row[1]:25s}")

            # Check if materials has any data
            result = connection.execute(text("SELECT COUNT(*) FROM materials"))
            count = result.fetchone()[0]
            print(f"\n  Rows in materials: {count}")

            # Check what tables the code expects
            print("\n3. TABLES REFERENCED IN MATERIALS_DB.PY:")
            print("-" * 60)
            print("  Expected by code:")
            print("    - product_lines (with frame_material column)")
            print("    - product_features (for joins)")
            print("    - unit_types (for joins)")

            # Check if these tables exist
            result = connection.execute(text("SHOW TABLES"))
            existing_tables = [row[0] for row in result]

            print("\n  Actually exist:")
            for table in ["product_lines", "product_features", "unit_types", "materials"]:
                exists = "YES" if table in existing_tables else "NO"
                print(f"    - {table}: {exists}")

            # Check properties table usage
            print("\n4. PROPERTIES TABLE USAGE:")
            print("-" * 60)
            result = connection.execute(text("SELECT COUNT(*) FROM properties"))
            count = result.fetchone()[0]
            print(f"  Rows in properties: {count}")
            print(f"  Status: IN USE (referenced in measure_sheet_db.py)")

        print("\n" + "="*60)
        print("Analysis complete!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_tables()
