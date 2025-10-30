"""Check if measure sheet 1080 data still exists in database"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    connection = session.connection()
    result = connection.execute(text("""
        SELECT line_item_number, product_type, width_initial, height_initial,
               cutdown_required, cutdown_height
        FROM measure_lines
        WHERE measure_sheet_id = 1080
        ORDER BY line_item_number
    """))

    rows = result.fetchall()
    print(f"Total rows found for measure sheet 1080: {len(rows)}\n")

    for row in rows:
        print(f"Line {row[0]:2d} - {row[1]:20s} - {row[2]}x{row[3]} - Cutdown Req: {row[4]}, Height: {row[5]}")
