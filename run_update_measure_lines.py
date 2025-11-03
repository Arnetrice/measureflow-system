#!/usr/bin/env python3
"""Update measure_lines table schema to add missing columns"""

from src.core.database.db import db_manager
from sqlalchemy import text
import os

def update_measure_lines_schema():
    """Add missing columns to measure_lines table"""
    try:
        print("\n" + "="*60)
        print("Updating measure_lines Table Schema")
        print("="*60 + "\n")

        # Read the SQL file
        sql_file_path = "update_measure_lines_schema.sql"

        if not os.path.exists(sql_file_path):
            print(f"ERROR: {sql_file_path} not found!")
            return False

        print(f"Reading SQL from: {sql_file_path}\n")
        with open(sql_file_path, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # Execute the ALTER TABLE statement
        engine = db_manager.get_engine()
        with engine.begin() as connection:
            print("Executing ALTER TABLE statement...\n")
            connection.execute(text(sql_content))

        print("\n" + "="*60)
        print("✅ measure_lines table updated successfully!")
        print("="*60 + "\n")

        # Verify columns were added
        with engine.begin() as connection:
            result = connection.execute(text("DESCRIBE measure_lines"))
            columns = [row[0] for row in result.fetchall()]
            print(f"Total columns in measure_lines: {len(columns)}\n")
            print("New columns added:")
            new_columns = ['floor', 'size_code', 'rough_width', 'rough_height',
                          'leg_height_initial', 'cutdown_height', 'cutdown_required',
                          'unit_type', 'material_type', 'glass_make_up', 'glass_color',
                          'privacy_glass', 'grid_type', 'grid_vertical_qty', 'grid_horizontal_qty',
                          'hardware_finish', 'door_finish', 'bore_prep', 'frame_depth',
                          'track_depth', 'swing_handing', 'wocd', 'mulled', 'fin_flange',
                          'int_trim', 'ext_trim', 'ext_casing_pattern', 'drywall', 'stucco',
                          'lift_scaffold', 'pool_screen', 'roof_access', 'product_mfg']

            for col in new_columns:
                if col in columns:
                    print(f"  ✓ {col}")
                else:
                    print(f"  ✗ {col} - NOT FOUND!")

        return True

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = update_measure_lines_schema()

    if success:
        print("\nYou can now save line items in measure sheets!")
    else:
        print("\nSchema update failed. Check errors above.")
