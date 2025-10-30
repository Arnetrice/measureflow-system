"""Clean up partial backup table from failed restore"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("Cleaning up measure_sheets_backup table...")

with db_manager.get_session() as session:
    # Check if table exists
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheets_backup'"))
    if result.fetchone():
        print("Dropping measure_sheets_backup table...")
        session.execute(text("DROP TABLE measure_sheets_backup"))
        session.commit()
        print("[SUCCESS] Backup table dropped")
    else:
        print("[INFO] Backup table does not exist")

print("\nVerifying cleanup...")
with db_manager.get_session() as session:
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheets_backup'"))
    if not result.fetchone():
        print("[SUCCESS] Backup table successfully removed")
    else:
        print("[ERROR] Backup table still exists")
