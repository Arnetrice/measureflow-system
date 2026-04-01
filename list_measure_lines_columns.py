#!/usr/bin/env python3
"""List all columns in measure_lines table"""

import sys
import os
from sqlalchemy import inspect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.core.database.db import db_manager

def list_columns():
    """List all columns in measure_lines table"""
    try:
        with db_manager.get_session() as session:
            inspector = inspect(session.connection())
            columns = inspector.get_columns('measure_lines')

            print("=" * 80)
            print(" measure_lines Table Columns")
            print("=" * 80)
            print(f"\nTotal columns: {len(columns)}\n")

            # Categorize columns
            generic = []
            sgd_specific = []
            swing_specific = []
            spec_specific = []
            other = []

            for col in columns:
                name = col['name']
                col_type = col['type']

                if name.startswith('sgd_'):
                    sgd_specific.append((name, str(col_type)))
                elif name.startswith('swing_door_'):
                    swing_specific.append((name, str(col_type)))
                elif name.startswith('spec_door_'):
                    spec_specific.append((name, str(col_type)))
                elif name in ['id', 'measure_sheet_id', 'line_item_number', 'room',
                             'product_type', 'width_initial', 'height_initial', 'width_final',
                             'height_final', 'quantity', 'notes', 'measure_type', 'created_at',
                             'updated_at']:
                    other.append((name, str(col_type)))
                else:
                    generic.append((name, str(col_type)))

            print(f"Generic Fields (used by all products): {len(generic)}")
            for name, col_type in generic:
                print(f"  {name:40} {col_type}")

            if sgd_specific:
                print(f"\nSGD-Specific Fields: {len(sgd_specific)}")
                for name, col_type in sgd_specific:
                    print(f"  {name:40} {col_type}")

            if swing_specific:
                print(f"\nSwing Door-Specific Fields: {len(swing_specific)}")
                for name, col_type in swing_specific:
                    print(f"  {name:40} {col_type}")

            if spec_specific:
                print(f"\nSpecialty Door-Specific Fields: {len(spec_specific)}")
                for name, col_type in spec_specific:
                    print(f"  {name:40} {col_type}")

            print(f"\nOther Fields (metadata): {len(other)}")
            for name, col_type in other:
                print(f"  {name:40} {col_type}")

            # Summary
            print("\n" + "=" * 80)
            print(" SUMMARY")
            print("=" * 80)
            unused_count = len(sgd_specific) + len(swing_specific) + len(spec_specific)
            print(f"Generic fields (USED): {len(generic)}")
            print(f"Product-specific fields (UNUSED): {unused_count}")
            print(f"  - SGD: {len(sgd_specific)}")
            print(f"  - Swing Door: {len(swing_specific)}")
            print(f"  - Specialty Door: {len(spec_specific)}")
            print(f"Metadata fields: {len(other)}")
            print(f"\nTotal columns: {len(columns)}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    list_columns()
