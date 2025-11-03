#!/usr/bin/env python3
"""
Initialize database schema for STH ERP V2
Reads and executes the SQL schema file
"""

import os
from src.core.database.db import db_manager
from sqlalchemy import text

def run_schema_initialization():
    """Read and execute the schema SQL file"""
    try:
        # Read the SQL schema file
        sql_file_path = "init_database_schema.sql"

        if not os.path.exists(sql_file_path):
            print(f"Error: SQL schema file not found: {sql_file_path}")
            return False

        print(f"Reading SQL schema from: {sql_file_path}")
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Split into individual statements
        statements = []
        current_statement = []

        for line in sql_content.splitlines():
            # Skip comments and empty lines
            stripped_line = line.strip()
            if not stripped_line or stripped_line.startswith('--'):
                continue

            current_statement.append(line)

            # If line ends with semicolon, it's the end of a statement
            if stripped_line.endswith(';'):
                statement = '\n'.join(current_statement)
                statements.append(statement)
                current_statement = []

        print(f"\nFound {len(statements)} SQL statements to execute")
        print("\nExecuting SQL statements...\n")

        # Execute each statement using raw connection
        engine = db_manager.get_engine()
        with engine.begin() as connection:
            for i, statement in enumerate(statements, 1):
                try:
                    # Show first 80 characters of each statement
                    preview = statement.strip()[:80].replace('\n', ' ')
                    print(f"[{i}/{len(statements)}] Executing: {preview}...")

                    connection.execute(text(statement))

                except Exception as e:
                    # Some statements might fail (like DROP TABLE if table doesn't exist)
                    # We continue anyway
                    if "Unknown table" in str(e) or "doesn't exist" in str(e):
                        print(f"  -> Skipped (table doesn't exist yet)")
                    elif "already exists" in str(e):
                        print(f"  -> Skipped (already exists)")
                    else:
                        print(f"  -> Warning: {str(e)}")

        print("\n" + "="*60)
        print("Database schema initialization completed successfully!")
        print("="*60 + "\n")

        return True

    except Exception as e:
        print(f"\nError initializing database schema: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("STH ERP V2 - Database Schema Initialization")
    print("="*60 + "\n")

    success = run_schema_initialization()

    if success:
        print("\nNext steps:")
        print("1. Verify the tables were created: python check_db_tables.py")
        print("2. Start your application: uvicorn main:app --reload")
    else:
        print("\nSchema initialization failed. Please check the errors above.")
