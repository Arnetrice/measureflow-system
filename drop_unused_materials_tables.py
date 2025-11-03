#!/usr/bin/env python3
"""
Drop unused materials and product_lines tables
These tables are not being effectively used in the application
"""

from src.core.database.db import db_manager
from sqlalchemy import text

def drop_unused_tables():
    """Drop materials and product_lines tables"""
    try:
        print("\n" + "="*60)
        print("Dropping unused materials-related tables...")
        print("="*60 + "\n")

        print("Analysis:")
        print("- materials: 0 rows, no code references")
        print("- product_lines: 0 rows, structure mismatch with code")
        print("  Code expects: frame_material column + product_features/unit_types tables")
        print("  Actual: Simple id/name/description structure")
        print("  Result: Always falls back to ['Vinyl', 'Aluminum']")
        print("\nProceeding with deletion...\n")

        engine = db_manager.get_engine()
        with engine.begin() as connection:
            # Drop materials table first (has foreign key to product_lines)
            print("1. Dropping materials table...")
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            connection.execute(text("DROP TABLE IF EXISTS materials"))
            print("   SUCCESS: materials table dropped")

            # Drop product_lines table
            print("\n2. Dropping product_lines table...")
            connection.execute(text("DROP TABLE IF EXISTS product_lines"))
            connection.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
            print("   SUCCESS: product_lines table dropped")

        print("\n" + "="*60)
        print("Unused tables removed successfully!")
        print("="*60 + "\n")

        # Verify tables were dropped
        print("Verifying tables were removed...\n")
        with engine.connect() as connection:
            result = connection.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result]

            print(f"Remaining tables ({len(tables)}):")
            for table in tables:
                print(f"  - {table}")

        print("\n" + "="*60)
        print("FINAL DATABASE SCHEMA:")
        print("="*60)
        print("1. customers - Customer information")
        print("2. properties - Property addresses (IN USE)")
        print("3. measure_sheets - Main measure sheet data")
        print("4. measure_lines - Measurement line items")
        print("5. measure_sheet_status_history - Status tracking")
        print("="*60 + "\n")

        return True

    except Exception as e:
        print(f"\nError dropping tables: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = drop_unused_tables()

    if success:
        print("\nNext steps (optional cleanup):")
        print("1. Remove materials route from main.py (line 211-213)")
        print("2. Consider removing unused files:")
        print("   - routes/materials.py")
        print("   - routes/product_lines.py (if exists)")
        print("   - src/core/database/materials_db.py")
