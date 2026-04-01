#!/usr/bin/env python3
"""
Test Defaults Saving - Diagnostic Script
Tests if the problematic defaults are actually being saved to the database
"""

import sys
import os
from sqlalchemy import text

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.core.database.db import db_manager

def test_defaults_for_measure_sheet(measure_sheet_id):
    """Check what defaults are actually saved for a measure sheet"""

    print("=" * 80)
    print(f" Testing Defaults for Measure Sheet: {measure_sheet_id}")
    print("=" * 80)

    try:
        with db_manager.get_session() as session:
            result = session.execute(text("""
                SELECT
                    -- SGD
                    sgd_same_tempered_glass, default_sgd_same_tempered_glass,
                    sgd_same_hardware_finish, default_sgd_same_hardware_finish,
                    -- Swing Door
                    swing_door_same_tempered_glass, default_swing_door_same_tempered_glass,
                    swing_door_same_hardware_finish, default_swing_door_same_hardware_finish,
                    swing_door_same_bore_prep, default_swing_door_same_bore_prep,
                    swing_door_same_prefinish, default_swing_door_same_prefinish,
                    -- Specialty Door
                    spec_door_same_tempered_glass, default_spec_door_same_tempered_glass,
                    spec_door_same_hardware_finish, default_spec_door_same_hardware_finish,
                    spec_door_same_bore_prep, default_spec_door_same_bore_prep,
                    spec_door_same_prefinish, default_spec_door_same_prefinish
                FROM measure_sheets
                WHERE measure_sheet_id = :ms_id
            """), {"ms_id": measure_sheet_id})

            row = result.fetchone()

            if not row:
                print(f"\n[ERROR] Measure sheet {measure_sheet_id} not found!")
                return False

            print("\n--- SGD Defaults ---")
            print(f"  Tempered Glass:")
            print(f"    Toggle: {row[0]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[1]}'")
            print(f"  Hardware Finish:")
            print(f"    Toggle: {row[2]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[3]}'")

            print("\n--- Swing Door Defaults ---")
            print(f"  Tempered Glass:")
            print(f"    Toggle: {row[4]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[5]}'")
            print(f"  Hardware Finish:")
            print(f"    Toggle: {row[6]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[7]}'")
            print(f"  Bore Prep:")
            print(f"    Toggle: {row[8]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[9]}'")
            print(f"  Prefinish:")
            print(f"    Toggle: {row[10]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[11]}'")

            print("\n--- Specialty Door Defaults ---")
            print(f"  Tempered Glass:")
            print(f"    Toggle: {row[12]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[13]}'")
            print(f"  Hardware Finish:")
            print(f"    Toggle: {row[14]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[15]}'")
            print(f"  Bore Prep:")
            print(f"    Toggle: {row[16]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[17]}'")
            print(f"  Prefinish:")
            print(f"    Toggle: {row[18]} (1=enabled, 0=disabled)")
            print(f"    Default Value: '{row[19]}'")

            # Check if any are set
            all_zeros = all(row[i] == 0 or row[i] is None for i in range(0, 20, 2))
            all_empty = all(not row[i] or row[i] == '' for i in range(1, 20, 2))

            print("\n" + "=" * 80)
            if all_zeros and all_empty:
                print(" [ISSUE] All toggles are 0 and all default values are empty!")
                print(" This confirms defaults are NOT being saved.")
            else:
                print(" [OK] At least some defaults are saved.")
            print("=" * 80)

            return True

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return False

def list_recent_measure_sheets():
    """List recent measure sheets to help with testing"""

    print("\n" + "=" * 80)
    print(" Recent Measure Sheets")
    print("=" * 80)

    try:
        with db_manager.get_session() as session:
            result = session.execute(text("""
                SELECT
                    ms.measure_sheet_id,
                    c.first_name,
                    c.last_name,
                    ms.status,
                    ms.created_at,
                    ms.includes_swing_door,
                    ms.includes_spec_door,
                    ms.includes_sgd
                FROM measure_sheets ms
                LEFT JOIN customers c ON ms.customer_id = c.customer_id
                ORDER BY ms.created_at DESC
                LIMIT 10
            """))

            rows = result.fetchall()

            if not rows:
                print("\n[INFO] No measure sheets found")
                return

            print("\nMeasure Sheet ID | Customer Name       | Status        | Created     | SGD | Swing | Spec")
            print("-" * 100)

            for row in rows:
                ms_id = row[0]
                name = f"{row[1]} {row[2]}" if row[1] else "Unknown"
                status = row[3] or "No Status"
                created = str(row[4])[:10] if row[4] else "Unknown"
                sgd = "Yes" if row[7] else "No"
                swing = "Yes" if row[5] else "No"
                spec = "Yes" if row[6] else "No"

                print(f"{ms_id:16} | {name:19} | {status:13} | {created} | {sgd:3} | {swing:5} | {spec:4}")

            print("\nTo test a specific measure sheet, run:")
            print(f"  python test_defaults_saving.py <measure_sheet_id>")

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    if len(sys.argv) > 1:
        measure_sheet_id = sys.argv[1]
        test_defaults_for_measure_sheet(measure_sheet_id)
    else:
        print("\nUsage: python test_defaults_saving.py <measure_sheet_id>")
        print("\nTo find a measure sheet ID:")
        print("  1. Open the UI and navigate to a measure sheet")
        print("  2. The ID is in the URL: /initial-measure/<ID>")
        print("  3. Or check browser DevTools Network tab when loading a measure sheet")
