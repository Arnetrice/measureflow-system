"""Record current database state before revert"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("RECORDING DATABASE STATE BEFORE REVERT")
print("=" * 60)

with db_manager.get_session() as session:
    # Count total measure sheets
    result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
    total_count = result.scalar()
    print(f"\nTotal measure sheets: {total_count}")

    # Count by initial status
    print("\nInitial Status Counts:")
    result = session.execute(text("""
        SELECT measure_status, COUNT(*) as count
        FROM measure_sheets
        GROUP BY measure_status
    """))
    for row in result:
        print(f"  {row[0]}: {row[1]}")

    # Count by final status
    print("\nFinal Status Counts:")
    result = session.execute(text("""
        SELECT final_measure_status, COUNT(*) as count
        FROM measure_sheets
        GROUP BY final_measure_status
    """))
    for row in result:
        status = row[0] if row[0] else "NULL"
        print(f"  {status}: {row[1]}")

    # Count status history entries
    result = session.execute(text("""
        SELECT COUNT(*) FROM measure_sheet_status_history
    """))
    history_count = result.scalar()
    print(f"\nTotal status history entries: {history_count}")

    # Verify final_measure_status column exists
    result = session.execute(text("DESCRIBE measure_sheets"))
    columns = [row[0] for row in result]
    has_final_status = 'final_measure_status' in columns
    print(f"\nfinal_measure_status column exists: {has_final_status}")

    # Check if status history table exists
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheet_status_history'"))
    history_table_exists = result.fetchone() is not None
    print(f"measure_sheet_status_history table exists: {history_table_exists}")

print("\n" + "=" * 60)
print("State recording complete. Ready for revert.")
print("=" * 60)
