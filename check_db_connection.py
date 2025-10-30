"""Check if database connection is working"""
from src.core.database.db import db_manager
from sqlalchemy import text
import time

print("Testing database connection...")
print(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}")

try:
    with db_manager.get_session() as session:
        result = session.execute(text("SELECT 1 as test"))
        row = result.fetchone()
        print(f"\nDatabase Status: CONNECTED")
        print(f"Test query result: {row[0]}")

        # Try to get a count of measure sheets
        result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
        count = result.scalar()
        print(f"Total measure sheets in database: {count}")

except Exception as e:
    print(f"\nDatabase Status: DISCONNECTED or ERROR")
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
