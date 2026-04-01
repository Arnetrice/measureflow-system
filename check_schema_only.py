#!/usr/bin/env python3
"""
Quick Database Schema Check
Created: 2026-01-20
Purpose: Check if all 74 required default fields exist in measure_sheets table
"""

import sys
import os
from sqlalchemy import inspect

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.database.db import db_manager

def check_schema():
    """Check if all required fields exist"""

    # All 74 required fields (37 pairs)
    required_fields = {
        # Windows (8 pairs)
        'window_same_material', 'default_window_same_material',
        'window_same_glass_rating', 'default_window_same_glass_rating',
        'window_same_glass_makeup', 'default_window_same_glass_makeup',
        'window_same_glass_color', 'default_window_same_glass_color',
        'window_same_privacy_glass', 'default_window_same_privacy_glass',
        'window_same_tempered_glass', 'default_window_same_tempered_glass',
        'window_same_frame_color', 'default_window_same_frame_color',
        'window_same_install_method', 'default_window_same_install_method',

        # SGD (9 pairs)
        'sgd_same_material', 'default_sgd_same_material',
        'sgd_same_glass_rating', 'default_sgd_same_glass_rating',
        'sgd_same_glass_makeup', 'default_sgd_same_glass_makeup',
        'sgd_same_glass_color', 'default_sgd_same_glass_color',
        'sgd_same_privacy_glass', 'default_sgd_same_privacy_glass',
        'sgd_same_tempered_glass', 'default_sgd_same_tempered_glass',
        'sgd_same_hardware_finish', 'default_sgd_same_hardware_finish',
        'sgd_same_frame_color', 'default_sgd_same_frame_color',
        'sgd_same_finish', 'default_sgd_same_finish',

        # Swing Door (10 pairs)
        'swing_door_same_material', 'default_swing_door_same_material',
        'swing_door_same_frame_color', 'default_swing_door_same_frame_color',
        'swing_door_same_glass_rating', 'default_swing_door_same_glass_rating',
        'swing_door_same_glass_makeup', 'default_swing_door_same_glass_makeup',
        'swing_door_same_glass_color', 'default_swing_door_same_glass_color',
        'swing_door_same_privacy_glass', 'default_swing_door_same_privacy_glass',
        'swing_door_same_tempered_glass', 'default_swing_door_same_tempered_glass',
        'swing_door_same_hardware_finish', 'default_swing_door_same_hardware_finish',
        'swing_door_same_bore_prep', 'default_swing_door_same_bore_prep',
        'swing_door_same_prefinish', 'default_swing_door_same_prefinish',

        # Specialty Door (10 pairs)
        'spec_door_same_material', 'default_spec_door_same_material',
        'spec_door_same_frame_color', 'default_spec_door_same_frame_color',
        'spec_door_same_glass_rating', 'default_spec_door_same_glass_rating',
        'spec_door_same_glass_makeup', 'default_spec_door_same_glass_makeup',
        'spec_door_same_glass_color', 'default_spec_door_same_glass_color',
        'spec_door_same_privacy_glass', 'default_spec_door_same_privacy_glass',
        'spec_door_same_tempered_glass', 'default_spec_door_same_tempered_glass',
        'spec_door_same_hardware_finish', 'default_spec_door_same_hardware_finish',
        'spec_door_same_bore_prep', 'default_spec_door_same_bore_prep',
        'spec_door_same_prefinish', 'default_spec_door_same_prefinish',
    }

    try:
        with db_manager.get_session() as session:
            inspector = inspect(session.connection())
            columns = inspector.get_columns('measure_sheets')
            column_names = set(col['name'] for col in columns)

            missing = required_fields - column_names
            existing = required_fields & column_names

            print("=" * 80)
            print(" measure_sheets Schema Check")
            print("=" * 80)
            print(f"\nTotal columns in table: {len(column_names)}")
            print(f"Required fields: {len(required_fields)} (74 fields / 37 pairs)")
            print(f"Existing fields: {len(existing)}/74")

            if missing:
                print(f"\n[ERROR] Missing fields: {len(missing)}")
                for field in sorted(missing):
                    print(f"  - {field}")
                print("\n[ACTION] Run migrations:")
                print("  mysql -u <user> -p <database> < migrations/add_all_missing_default_fields.sql")
                return False
            else:
                print("\n[OK] All 74 required fields are present!")
                print("\n[OK] No migrations needed!")
                print("\n[READY] Phase 2 code changes can be tested")
                return True

    except Exception as e:
        print(f"[ERROR] Failed to check schema: {e}")
        return False

if __name__ == '__main__':
    success = check_schema()
    sys.exit(0 if success else 1)
