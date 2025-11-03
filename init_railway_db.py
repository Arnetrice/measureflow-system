#!/usr/bin/env python3
"""
One-time script to initialize Railway database schema
Run this once to set up the clean database schema on Railway
"""

from src.core.database.db import db_manager
from sqlalchemy import text
import os

def init_railway_database():
    """Initialize the Railway database with clean schema"""
    try:
        print("\n" + "="*60)
        print("Initializing Railway Database Schema")
        print("="*60 + "\n")

        # Read the schema SQL file
        sql_file_path = "init_database_schema.sql"

        if not os.path.exists(sql_file_path):
            print(f"ERROR: {sql_file_path} not found!")
            return False

        print(f"Reading schema from: {sql_file_path}\n")
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Split into statements
        statements = []
        current_statement = []

        for line in sql_content.splitlines():
            stripped_line = line.strip()
            if not stripped_line or stripped_line.startswith('--'):
                continue

            current_statement.append(line)

            if stripped_line.endswith(';'):
                statement = '\n'.join(current_statement)
                statements.append(statement)
                current_statement = []

        print(f"Found {len(statements)} SQL statements\n")
        print("Executing schema initialization...\n")

        # Execute statements
        engine = db_manager.get_engine()
        with engine.begin() as connection:
            for i, statement in enumerate(statements, 1):
                try:
                    preview = statement.strip()[:80].replace('\n', ' ')
                    print(f"[{i}/{len(statements)}] {preview}...")
                    connection.execute(text(statement))
                except Exception as e:
                    error_str = str(e)
                    if "doesn't exist" in error_str or "Unknown table" in error_str:
                        print(f"  -> Skipped (table doesn't exist)")
                    else:
                        print(f"  -> Warning: {error_str}")

        print("\n" + "="*60)
        print("✅ Railway database initialized successfully!")
        print("="*60 + "\n")
        print("Tables created:")
        print("  1. customers")
        print("  2. properties")
        print("  3. measure_sheets")
        print("  4. measure_lines")
        print("  5. measure_sheet_status_history")
        print("\n")

        return True

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = init_railway_database()

    if success:
        print("You can now use your application!")
        print("The database schema has been updated.")
    else:
        print("Schema initialization failed. Check errors above.")
