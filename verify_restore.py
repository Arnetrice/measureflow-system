"""Verify database state after restore"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("VERIFYING DATABASE STATE AFTER RESTORE")
print("=" * 60)

with db_manager.get_session() as session:
    # Check if final_measure_status column exists
    print("\nChecking measure_sheets table structure:")
    result = session.execute(text("DESCRIBE measure_sheets"))
    columns = {row[0]: row[1] for row in result}

    has_final_status = 'final_measure_status' in columns
    print(f"  final_measure_status column exists: {has_final_status}")

    if has_final_status:
        print(f"  Column type: {columns['final_measure_status']}")
        print("  [SUCCESS] Column successfully restored")
    else:
        print("  [ERROR] Column should have been restored!")

    # Check if status history table exists
    print("\nChecking for measure_sheet_status_history table:")
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheet_status_history'"))
    history_table_exists = result.fetchone() is not None

    print(f"  measure_sheet_status_history table exists: {history_table_exists}")

    if history_table_exists:
        print("  [SUCCESS] Table successfully restored")

        # Show table structure
        result = session.execute(text("DESCRIBE measure_sheet_status_history"))
        print("\n  Table structure:")
        for row in result:
            print(f"    {row[0]}: {row[1]}")

    else:
        print("  [ERROR] Table should have been restored!")

    # Count status history entries (should be 0 after restore)
    if history_table_exists:
        result = session.execute(text("SELECT COUNT(*) FROM measure_sheet_status_history"))
        count = result.scalar()
        print(f"\n  Status history entries: {count}")

    # Check final_measure_status values
    print("\nFinal Status Distribution:")
    result = session.execute(text("""
        SELECT final_measure_status, COUNT(*) as count
        FROM measure_sheets
        GROUP BY final_measure_status
    """))
    for row in result:
        status = row[0] if row[0] else "NULL"
        print(f"  {status}: {row[1]}")

    # Count total measure sheets
    result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
    total_count = result.scalar()
    print(f"\nTotal measure sheets: {total_count}")

print("\n" + "=" * 60)
print("Verification complete.")
print("=" * 60)
