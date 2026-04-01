import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from sqlalchemy import text
from core.database.db import db_manager

print("=== CHECKING NOTES FOR MEASURE SHEET 19 ===\n")

with db_manager.get_session() as session:
    result = session.execute(text("""
        SELECT measure_sheet_id, project_number, version, 
               general_notes, final_notes, measure_status, final_measure_status
        FROM measure_sheets
        WHERE measure_sheet_id = 19
    """))
    sheet = result.fetchone()
    
    if sheet:
        print(f"Measure Sheet ID: {sheet[0]}")
        print(f"Project Number: {sheet[1]}")
        print(f"Version: {sheet[2]}")
        print(f"Measure Status: {sheet[5]}")
        print(f"Final Measure Status: {sheet[6]}")
        print(f"\nGENERAL NOTES (Initial Notes):")
        print(f"  '{sheet[3]}'")
        print(f"\nFINAL NOTES:")
        print(f"  '{sheet[4]}'")
        
        if not sheet[3] or sheet[3].strip() == '':
            print("\n⚠️ General notes are empty!")
        else:
            print(f"\n✓ General notes exist (length: {len(sheet[3])} characters)")
    else:
        print("Measure sheet 19 not found!")
