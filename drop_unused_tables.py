#!/usr/bin/env python3
"""
Drop unused window_defaults and door_defaults tables
These tables were never integrated into the application
"""

from src.core.database.db import db_manager
from sqlalchemy import text

def drop_unused_tables():
    """Drop window_defaults and door_defaults tables"""
    try:
        print("\n" + "="*60)
        print("Dropping unused tables...")
        print("="*60 + "\n")

        engine = db_manager.get_engine()
        with engine.begin() as connection:
            # Drop window_defaults table
            print("1. Dropping window_defaults table...")
            connection.execute(text("DROP TABLE IF EXISTS window_defaults"))
            print("   SUCCESS: window_defaults table dropped")

            # Drop door_defaults table
            print("\n2. Dropping door_defaults table...")
            connection.execute(text("DROP TABLE IF EXISTS door_defaults"))
            print("   SUCCESS: door_defaults table dropped")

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

        return True

    except Exception as e:
        print(f"\nError dropping tables: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\nThese tables are not used in the application:")
    print("- window_defaults: Defaults are stored in measure_sheets table")
    print("- door_defaults: Defaults are stored in measure_sheets table")
    print("\nProceeding with removal...\n")

    success = drop_unused_tables()

    if success:
        print("\nNext steps (optional cleanup):")
        print("1. Remove window_defaults route from main.py (line 204-205)")
        print("2. Remove door_defaults route from main.py (line 208-209)")
        print("3. Delete unused files:")
        print("   - routes/window_defaults.py")
        print("   - routes/door_defaults.py")
        print("   - src/core/database/window_defaults_db.py")
        print("   - src/core/database/door_defaults_db.py")
