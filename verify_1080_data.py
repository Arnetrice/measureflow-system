"""Verify measure sheet 1080 data structure"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    # Check line items count
    result = session.execute(text("""
        SELECT COUNT(*) FROM measure_lines WHERE measure_sheet_id = 1080
    """))
    count = result.scalar()
    print(f"Total line items in database: {count}")

    # Check first few line items
    result = session.execute(text("""
        SELECT line_item_number, product_type, unit_type, width_initial, height_initial,
               quantity, floor, material_type, frame_color
        FROM measure_lines
        WHERE measure_sheet_id = 1080
        ORDER BY line_item_number
        LIMIT 10
    """))

    rows = result.fetchall()
    print(f"\nFirst 10 line items:")
    for row in rows:
        print(f"Line {row[0]:2d}: {row[1]:20s} - {row[2]:15s} - {row[3]}x{row[4]} - Qty: {row[5]} - Floor: {row[6]} - Material: {row[7]} - Color: {row[8]}")

    # Check if measure_sheet exists
    result = session.execute(text("""
        SELECT measure_sheet_id, job_number, status
        FROM measure_sheets
        WHERE measure_sheet_id = 1080
    """))

    ms_row = result.fetchone()
    if ms_row:
        print(f"\nMeasure Sheet 1080 exists: Job #{ms_row[1]}, Status: {ms_row[2]}")
    else:
        print(f"\nWARNING: Measure Sheet 1080 does NOT exist in measure_sheets table!")
