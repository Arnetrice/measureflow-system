"""Check measure_sheets table structure"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    # Get column names
    result = session.execute(text("""
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = 'measure_sheets'
        ORDER BY ORDINAL_POSITION
    """))

    columns = result.fetchall()
    print(f"Columns in measure_sheets table:")
    for col in columns:
        print(f"  - {col[0]}")

    # Check if measure sheet 1080 exists
    result = session.execute(text("""
        SELECT *
        FROM measure_sheets
        WHERE measure_sheet_id = 1080
    """))

    row = result.fetchone()
    if row:
        print(f"\nMeasure Sheet 1080 exists")
        print(f"Row data: {row}")
    else:
        print(f"\nWARNING: Measure Sheet 1080 does NOT exist!")
        print("\nCreating measure sheet 1080...")

        session.execute(text("""
            INSERT INTO measure_sheets (measure_sheet_id, status)
            VALUES (1080, 'draft')
        """))
        session.commit()
        print("Measure sheet 1080 created!")
