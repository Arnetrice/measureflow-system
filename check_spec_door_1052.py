#!/usr/bin/env python3
"""
Check specialty door details for measure sheet 1052
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.database.db import DatabaseManager
from sqlalchemy import text

def check_spec_door_1052():
    """Check the specialty door line items for measure sheet 1052"""

    db_manager = DatabaseManager()

    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Query specialty door line items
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
                quantity,
                notes,
                measure_type
            FROM measure_lines
            WHERE measure_sheet_id = '1052'
              AND product_type = 'Specialty Door'
            ORDER BY line_item_number, measure_type
            """)

            results = connection.execute(query).fetchall()

            if results:
                print("=== Specialty Door Line Items for Measure Sheet 1052 ===\n")
                for row in results:
                    print(f"Line ID: {row[0]}")
                    print(f"Line Item Number: {row[1]}")
                    print(f"Room: {row[2]}")
                    print(f"Product Type: {row[3]}")
                    print(f"Unit Type: {row[4]}")
                    print(f"Door Finish (prefinish): {row[5]}")
                    print(f"Hardware Finish: {row[6]}")
                    print(f"Bore Prep: {row[7]}")
                    print(f"Width: {row[8]}")
                    print(f"Height: {row[9]}")
                    print(f"Quantity: {row[10]}")
                    print(f"Notes: {row[11]}")
                    print(f"Measure Type: {row[12]}")
                    print("-" * 60)
                print()

                # Check defaults from measure_sheets table
                defaults_query = text("""
                SELECT
                    spec_door_same_prefinish,
                    default_spec_door_same_prefinish,
                    spec_door_same_hardware_finish,
                    default_spec_door_same_hardware_finish,
                    spec_door_same_bore_prep,
                    default_spec_door_same_bore_prep
                FROM measure_sheets
                WHERE measure_sheet_id = '1052'
                """)

                defaults = connection.execute(defaults_query).fetchone()

                print("=== Specialty Door Defaults ===")
                print(f"spec_door_same_prefinish: {defaults[0]}")
                print(f"default_spec_door_same_prefinish: {defaults[1]}")
                print(f"spec_door_same_hardware_finish: {defaults[2]}")
                print(f"default_spec_door_same_hardware_finish: {defaults[3]}")
                print(f"spec_door_same_bore_prep: {defaults[4]}")
                print(f"default_spec_door_same_bore_prep: {defaults[5]}")

            else:
                print("No specialty door line items found for measure sheet 1052")

    except Exception as e:
        print(f"Error checking specialty door: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_spec_door_1052()
