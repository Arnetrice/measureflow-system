"""Check swing door data in database"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    result = session.execute(text("""
        SELECT line_item_number, product_type, unit_type,
               swing_handing, frame_depth, decorative_glass
        FROM measure_lines
        WHERE measure_sheet_id = 1080
        AND product_type = 'Swing Door'
        ORDER BY line_item_number
    """))

    rows = result.fetchall()
    print(f"Swing Doors in measure sheet 1080:\n")
    for row in rows:
        print(f"Line {row[0]:2d}: {row[1]:15s} - Unit: {row[2]:20s} - Handing: {row[3]} - Frame Depth: {row[4]} - Decorative Glass: {row[5]}")
