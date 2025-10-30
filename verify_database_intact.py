"""Verify database integrity after failed corrupted restore"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("VERIFYING DATABASE INTEGRITY AFTER FAILED RESTORE")
print("=" * 60)

with db_manager.get_session() as session:
    # Check total measure sheets count
    result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
    total_count = result.scalar()
    print(f"\nTotal measure sheets: {total_count}")

    if total_count == 51:
        print("  [SUCCESS] Count matches expected (51)")
    else:
        print(f"  [ERROR] Count should be 51, got {total_count}")

    # Check if measure sheet 1080 still exists
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status, final_measure_status
        FROM measure_sheets
        WHERE measure_sheet_id = 1080
    """))

    row = result.fetchone()
    if row:
        print(f"\nMeasure sheet 1080 exists:")
        print(f"  ID: {row[0]}, Project: {row[1]}")
        print(f"  Initial Status: {row[2]}, Final Status: {row[3]}")
        print("  [SUCCESS] Data intact")
    else:
        print("\n[ERROR] Measure sheet 1080 missing!")

    # Check for measure_sheets_backup table (should NOT exist if rollback worked)
    result = session.execute(text("SHOW TABLES LIKE 'measure_sheets_backup'"))
    backup_table_exists = result.fetchone() is not None

    print(f"\nmeasure_sheets_backup table exists: {backup_table_exists}")
    if not backup_table_exists:
        print("  [SUCCESS] No backup table created (rollback worked)")
    else:
        print("  [WARNING] Backup table exists - checking if it has data...")
        result = session.execute(text("SELECT COUNT(*) FROM measure_sheets_backup"))
        backup_count = result.scalar()
        print(f"  Backup table records: {backup_count}")

    # Verify final_measure_status column still exists
    result = session.execute(text("DESCRIBE measure_sheets"))
    columns = [row[0] for row in result]

    if 'final_measure_status' in columns:
        print("\n[SUCCESS] final_measure_status column still exists")
    else:
        print("\n[ERROR] final_measure_status column missing!")

    # Check status distribution
    print("\nFinal Status Distribution:")
    result = session.execute(text("""
        SELECT final_measure_status, COUNT(*) as count
        FROM measure_sheets
        GROUP BY final_measure_status
    """))
    for row in result:
        status = row[0] if row[0] else "NULL"
        print(f"  {status}: {row[1]}")

print("\n" + "=" * 60)
print("DATABASE INTEGRITY CHECK COMPLETE")
print("=" * 60)
