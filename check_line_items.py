#!/usr/bin/env python3
"""Check if line items exist for measure sheet 1"""

from src.core.database.db import db_manager
from sqlalchemy import text

try:
    engine = db_manager.get_engine()
    with engine.begin() as connection:
        # Check measure sheet 1
        ms_result = connection.execute(text("""
            SELECT measure_sheet_id, project_number, measure_status, customer_id
            FROM measure_sheets
            WHERE measure_sheet_id = 1 OR project_number = 'P-11111'
        """))

        print("\n=== MEASURE SHEETS ===")
        for row in ms_result:
            print(f"ID: {row[0]}, Project: {row[1]}, Status: {row[2]}, Customer ID: {row[3]}")

        # Check line items
        lines_result = connection.execute(text("""
            SELECT measure_line_id, measure_sheet_id, line_item_number, room, product_type, measure_type
            FROM measure_lines
            WHERE measure_sheet_id IN (
                SELECT measure_sheet_id FROM measure_sheets
                WHERE measure_sheet_id = 1 OR project_number = 'P-11111'
            )
            ORDER BY measure_sheet_id, line_item_number, measure_type
        """))

        print("\n=== LINE ITEMS ===")
        line_count = 0
        for row in lines_result:
            print(f"Line ID: {row[0]}, MS ID: {row[1]}, Item #: {row[2]}, Room: {row[3]}, Type: {row[4]}, Measure: {row[5]}")
            line_count += 1

        print(f"\nTotal line items found: {line_count}")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
