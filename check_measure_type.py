"""Fix measure_type for line items in 1080"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    # Update all line items to have measure_type = 'Initial'
    result = session.execute(text("""
        UPDATE measure_lines
        SET measure_type = 'Initial'
        WHERE measure_sheet_id = 1080
    """))

    session.commit()
    print(f"Updated {result.rowcount} line items to measure_type = 'Initial'")

    # Verify the update
    result = session.execute(text("""
        SELECT measure_type, COUNT(*)
        FROM measure_lines
        WHERE measure_sheet_id = 1080
        GROUP BY measure_type
    """))

    counts = result.fetchall()
    print(f"\nCounts by measure_type after update:")
    for row in counts:
        measure_type = row[0] if row[0] else "NULL"
        print(f"  {measure_type}: {row[1]} line items")
