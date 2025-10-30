"""Make changes to database between Time 1 and Time 2"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("Making changes between Time 1 and Time 2...")

with db_manager.get_session() as session:
    # Change 1: Finalize measure sheet 1003 (currently Draft)
    print("\n1. Finalizing measure sheet 1003 (P-00004)...")
    session.execute(text("""
        UPDATE measure_sheets
        SET measure_status = 'Finalized',
            finalized_by = 'Test User',
            finalized_at = NOW()
        WHERE measure_sheet_id = 1003
    """))
    print("   [SUCCESS] Changed from Draft to Finalized")

    # Change 2: Complete final measure for sheet 1000 (currently Not Started)
    print("\n2. Completing final measure for sheet 1000 (P-00001)...")
    session.execute(text("""
        UPDATE measure_sheets
        SET final_measure_status = 'Completed'
        WHERE measure_sheet_id = 1000
    """))
    print("   [SUCCESS] Changed from Not Started to Completed")

    session.commit()

print("\n" + "=" * 60)
print("Verifying changes...")
print("=" * 60)

with db_manager.get_session() as session:
    # Verify change 1
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status
        FROM measure_sheets
        WHERE measure_sheet_id = 1003
    """))
    row = result.fetchone()
    print(f"\nMeasure sheet 1003:")
    print(f"  Project: {row[1]}, Status: {row[2]}")

    # Verify change 2
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, final_measure_status
        FROM measure_sheets
        WHERE measure_sheet_id = 1000
    """))
    row = result.fetchone()
    print(f"\nMeasure sheet 1000:")
    print(f"  Project: {row[1]}, Final Status: {row[2]}")

    # Show new counts
    print("\nNew Status Counts:")
    result = session.execute(text("""
        SELECT measure_status, COUNT(*) FROM measure_sheets
        GROUP BY measure_status
        ORDER BY measure_status
    """))
    for row in result:
        print(f"  Initial - {row[0]}: {row[1]}")

    result = session.execute(text("""
        SELECT final_measure_status, COUNT(*) FROM measure_sheets
        GROUP BY final_measure_status
        ORDER BY final_measure_status
    """))
    for row in result:
        print(f"  Final - {row[0]}: {row[1]}")

print("\n[SUCCESS] Changes complete")
