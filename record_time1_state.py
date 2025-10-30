"""Record database state at Time 1"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("=" * 60)
print("TIME 1 STATE - Before Any Changes")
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
        ORDER BY measure_status
    """))
    for row in result:
        print(f"  {row[0]}: {row[1]}")

    # Count by final status
    print("\nFinal Status Counts:")
    result = session.execute(text("""
        SELECT final_measure_status, COUNT(*) as count
        FROM measure_sheets
        GROUP BY final_measure_status
        ORDER BY final_measure_status
    """))
    for row in result:
        status = row[0] if row[0] else "NULL"
        print(f"  {status}: {row[1]}")

    # Get a specific Draft measure sheet to finalize
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status
        FROM measure_sheets
        WHERE measure_status = 'Draft'
        LIMIT 1
    """))
    draft_row = result.fetchone()
    if draft_row:
        print(f"\nSelected Draft measure sheet to finalize:")
        print(f"  ID: {draft_row[0]}, Project: {draft_row[1]}, Status: {draft_row[2]}")

    # Get a finalized measure sheet to complete
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status, final_measure_status
        FROM measure_sheets
        WHERE measure_status = 'Finalized' AND final_measure_status = 'Not Started'
        LIMIT 1
    """))
    finalized_row = result.fetchone()
    if finalized_row:
        print(f"\nSelected Finalized measure sheet to complete:")
        print(f"  ID: {finalized_row[0]}, Project: {finalized_row[1]}")
        print(f"  Initial Status: {finalized_row[2]}, Final Status: {finalized_row[3]}")

print("\n" + "=" * 60)
