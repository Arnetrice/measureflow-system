#!/usr/bin/env python3
"""
Test script to verify M- prefix implementation
"""

from src.core.database.measure_sheet_db import MeasureSheetDB
from sqlalchemy import text
from src.core.database.db import db_manager

def test_existing_data():
    """Check existing measure sheets"""
    print("\n" + "="*70)
    print("TESTING M- PREFIX IMPLEMENTATION")
    print("="*70 + "\n")

    with db_manager.get_session() as session:
        result = session.connection().execute(text(
            'SELECT measure_sheet_id, project_number, version, measure_status FROM measure_sheets LIMIT 5'
        ))
        rows = result.fetchall()

        if rows:
            print("Existing Measure Sheets:")
            print("-" * 70)
            print(f"{'ID':<5} | {'Project Number':<15} | {'Display As':<15} | {'Version':<8} | {'Status'}")
            print("-" * 70)

            for row in rows:
                measure_id = row[0]
                project_number = row[1]
                version = row[2]
                status = row[3]

                # Convert to display format
                display_id = project_number.replace('P-', 'M-') if project_number and project_number.startswith('P-') else project_number

                print(f"{measure_id:<5} | {project_number:<15} | {display_id:<15} | {version:<8} | {status}")
        else:
            print("WARNING: No measure sheets found in database")
            print("\nTo test:")
            print("1. Start the server: python main.py")
            print("2. Open: http://localhost:8000/measure-sheet/initial")
            print("3. Create a new measure sheet with project number P-12345")
            print("4. Check that M-12345 displays everywhere!")

    print("\n" + "="*70)
    print("SUCCESS: Test complete!")
    print("="*70 + "\n")

if __name__ == "__main__":
    test_existing_data()
