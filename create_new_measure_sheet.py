"""Create a new measure sheet after Time 2"""
from src.core.database.db import db_manager
from sqlalchemy import text

print("Creating new measure sheet after Time 2...")

with db_manager.get_session() as session:
    # Create new measure sheet (using customer_id 1 which exists)
    session.execute(text("""
        INSERT INTO measure_sheets (
            project_number, customer_id, created_by, created_at,
            measure_status, property_id, version, final_measure_status
        ) VALUES (
            'P-TEST30', 1, 'Test User Time 3', NOW(),
            'Draft', 1, 1, 'Not Started'
        )
    """))

    session.commit()

    # Get the new measure sheet ID
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, created_by
        FROM measure_sheets
        WHERE project_number = 'P-TEST30'
    """))
    row = result.fetchone()

    if row:
        print(f"\n[SUCCESS] New measure sheet created:")
        print(f"  ID: {row[0]}")
        print(f"  Project: {row[1]}")
        print(f"  Created By: {row[2]}")

    # Show new total
    result = session.execute(text("SELECT COUNT(*) FROM measure_sheets"))
    total = result.scalar()
    print(f"\nTotal measure sheets now: {total}")

print("\n[SUCCESS] Additional change complete")
