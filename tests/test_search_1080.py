"""Test if measure sheet 1080 search works after restore"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("Testing search for measure sheet 1080...")

with db_manager.get_session() as session:
    # Simulate the search query that was failing
    result = session.execute(text("""
        SELECT
            ms.measure_sheet_id,
            ms.project_number,
            ms.version,
            ms.measure_status,
            ms.final_measure_status,
            ms.created_at,
            ms.created_by,
            ms.general_notes
        FROM measure_sheets ms
        WHERE ms.measure_sheet_id = 1080
    """))

    row = result.fetchone()

    if row:
        print("\n[SUCCESS] Search query executed successfully!")
        print(f"\nMeasure Sheet Details:")
        print(f"  ID: {row[0]}")
        print(f"  Project Number: {row[1]}")
        print(f"  Version: {row[2]}")
        print(f"  Initial Status: {row[3]}")
        print(f"  Final Status: {row[4]}")
        print(f"  Created At: {row[5]}")
        print(f"  Created By: {row[6]}")
    else:
        print("\n[ERROR] Measure sheet 1080 not found")

    # Also test search by project number
    print("\n" + "=" * 60)
    print("Testing search by project number P-12354...")

    result = session.execute(text("""
        SELECT
            ms.measure_sheet_id,
            ms.project_number,
            ms.measure_status,
            ms.final_measure_status
        FROM measure_sheets ms
        WHERE ms.project_number = 'P-12354'
    """))

    row = result.fetchone()

    if row:
        print("\n[SUCCESS] Project search executed successfully!")
        print(f"  ID: {row[0]}, Project: {row[1]}")
        print(f"  Initial Status: {row[2]}, Final Status: {row[3]}")
    else:
        print("\n[ERROR] Project P-12354 not found")
