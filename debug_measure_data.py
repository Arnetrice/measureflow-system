#!/usr/bin/env python3
"""
Debug script to check measure sheet data structure
"""

import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def debug_measure_sheet(measure_id):
    """Debug a specific measure sheet"""
    db = MeasureSheetDB()
    
    print(f"🔍 Debugging Measure Sheet ID: {measure_id}")
    print("=" * 50)
    
    sheet = db.get_measure_sheet_by_id(measure_id)
    if not sheet:
        print("❌ Measure sheet not found")
        return
    
    print(f"✅ Customer: {sheet['customer_name']}")
    print(f"📊 Total lines: {len(sheet['lines'])}")
    print()
    
    print("📋 Line details:")
    for i, line in enumerate(sheet['lines'][:5]):  # Show first 5 lines
        print(f"  Line {i+1}:")
        print(f"    Room: {line['room']}")
        print(f"    Type: {line['window_type']}")
        print(f"    Available fields: {list(line.keys())}")
        print(f"    Initial Width: {line['initial_width']}")
        print(f"    Initial Height: {line['initial_height']}")
        print()
    
    # Show all available fields from first line
    if sheet['lines']:
        print(f"🔍 Available fields in line data: {list(sheet['lines'][0].keys())}")

if __name__ == "__main__":
    debug_measure_sheet('1008') 