"""Verify database state after revert"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("VERIFYING DATABASE STATE AFTER REVERT")
print("=" * 60)

with db_manager.get_session() as session:
    # Check if final_measure_status column still exists
    print("\nChecking measure_sheets table structure:")
    result = session.execute(text("DESCRIBE measure_sheets"))
    columns = [row[0] for row in result]

    has_final_status = 'final_measure_status' in columns
    print(f"  final_measure_status column exists: {has_final_status}")

    if has_final_status:
        print("  [ERROR] Column should have been removed!")
    else:
        print("  [SUCCESS] Column successfully removed")

    # Check if status history table still exists
    print("\nChecking for measure_sheet_status_history table:")
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheet_status_history'"))
    history_table_exists = result.fetchone() is not None

    print(f"  measure_sheet_status_history table exists: {history_table_exists}")

    if history_table_exists:
        print("  [ERROR] Table should have been dropped!")
    else:
        print("  [SUCCESS] Table successfully dropped")

    # Count total measure sheets (should remain the same)
    result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
    total_count = result.scalar()
    print(f"\nTotal measure sheets (should be 51): {total_count}")

    if total_count == 51:
        print("  [SUCCESS] All measure sheet data intact")
    else:
        print(f"  [WARNING] Count changed from 51 to {total_count}")

print("\n" + "=" * 60)
print("Verification complete.")
print("=" * 60)
