"""Check if measure sheet 1080 exists in database"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    # Check if measure sheet 1080 exists
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status, created_by
        FROM measure_sheets
        WHERE measure_sheet_id = 1080
    """))

    row = result.fetchone()

    if row:
        print(f"Measure sheet 1080 EXISTS:")
        print(f"  ID: {row[0]}")
        print(f"  Project Number: {row[1]}")
        print(f"  Status: {row[2]}")
        print(f"  Created By: {row[3]}")
    else:
        print("Measure sheet 1080 NOT FOUND in database")

    # Check by project number
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, measure_status
        FROM measure_sheets
        WHERE project_number = 'P-12354'
    """))

    row = result.fetchone()
    print(f"\nSearching by project number P-12354:")
    if row:
        print(f"  Found: ID={row[0]}, Project={row[1]}, Status={row[2]}")
    else:
        print("  NOT FOUND")
