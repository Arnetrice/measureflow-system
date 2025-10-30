#!/usr/bin/env python3
"""
Check all line items for measure sheet 1052
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.database.db import DatabaseManager
from sqlalchemy import text

def check_all_lines_1052():
    """Check all line items for measure sheet 1052"""

    db_manager = DatabaseManager()

    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Query all line items
            query = text("""
            SELECT
                line_id,
                line_item_number,
                room,
                product_type,
                unit_type,
                door_finish,
                hardware_finish,
                bore_prep,
                width_initial,
                height_initial,
                measure_type
            FROM measure_lines
            WHERE measure_sheet_id = '1052'
            ORDER BY line_item_number, measure_type
            """)

            results = connection.execute(query).fetchall()

            if results:
                print("=== All Line Items for Measure Sheet 1052 ===\n")
                for row in results:
                    print(f"Line ID: {row[0]} | Item #: {row[1]} | Room: {row[2]}")
                    print(f"  Product: {row[3]} | Unit Type: {row[4]}")
                    print(f"  Door Finish: '{row[5]}' | Hardware: '{row[6]}' | Bore Prep: '{row[7]}'")
                    print(f"  Size: {row[8]} x {row[9]} | Type: {row[10]}")
                    print("-" * 60)
                print(f"\nTotal line items: {len(results)}")
            else:
                print("No line items found for measure sheet 1052")

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_all_lines_1052()
