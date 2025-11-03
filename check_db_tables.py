#!/usr/bin/env python3
"""Check what tables exist in the database"""

from src.core.database.db import db_manager
from sqlalchemy import text

def check_tables():
    try:
        print("Checking database tables...")
        with db_manager.get_session() as session:
            result = session.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result]

            if tables:
                print(f"\nFound {len(tables)} tables:")
                for table in tables:
                    print(f"  - {table}")
            else:
                print("\nNo tables found in database")

            return tables
    except Exception as e:
        print(f"\nError checking tables: {e}")
        return []

if __name__ == "__main__":
    check_tables()
