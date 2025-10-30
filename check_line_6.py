"""Check line item 6 data"""
from src.core.database.db import db_manager
from sqlalchemy import text

with db_manager.get_session() as session:
    result = session.execute(text("""
        SELECT line_item_number, product_type, unit_type,
               width_initial, height_initial, quantity, floor,
               room, fin_flange, mulled, notes,
               material_type, frame_color, glass_make_up, glass_rating
        FROM measure_lines
        WHERE measure_sheet_id = 1080 AND line_item_number = 6
    """))

    row = result.fetchone()
    if row:
        print(f"Line Item 6 Data:")
        print(f"  Line Number: {row[0]}")
        print(f"  Product Type: {row[1]}")
        print(f"  Unit Type: {row[2]}")
        print(f"  Size: {row[3]} x {row[4]}")
        print(f"  Quantity: {row[5]}")
        print(f"  Floor: {row[6]}")
        print(f"  Room: {row[7] if row[7] else 'NULL/EMPTY'}")
        print(f"  Fin Flange: {row[8] if row[8] else 'NULL/EMPTY'}")
        print(f"  Mulled: {row[9]}")
        print(f"  Notes: {row[10] if row[10] else 'EMPTY'}")
        print(f"  Material Type: {row[11]}")
        print(f"  Frame Color: {row[12]}")
        print(f"  Glass Make Up: {row[13]}")
        print(f"  Glass Rating: {row[14]}")
    else:
        print("Line item 6 not found!")
