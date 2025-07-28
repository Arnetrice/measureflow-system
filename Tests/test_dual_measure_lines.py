#!/usr/bin/env python3
"""
Test script to verify that both Initial and Final measure lines are created
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def test_dual_measure_lines():
    """Test creating measure sheet with both Initial and Final lines"""
    
    # Test payload
    test_payload = {
        "customer_info": {
            "first_name": "Dual",
            "last_name": "Test",
            "email": "dual@test.com",
            "phone": "555-999-8888",
            "address": "456 Test Avenue",
            "city": "Test City",
            "state": "FL",
            "zip": "54321"
        },
        "sheet_metadata": {
            "created_by": "Sales Rep Test",
            "glass_type": "Impact",
            "frame_color": "White",
            "glass_color": "Clear",
            "frame_type": "Vinyl",
            "lift_scaffold": "Yes",
            "pool_screen": "No",
            "roof_access": "Yes",
            "finance": "Cash",
            "general_notes": "Test dual measure lines"
        },
        "line_items": [
            {
                "room": "Living Room",
                "floor": 1,
                "quantity": 2,
                "width": 48.5,
                "height": 72.0,
                "type": "Double Hung",
                "tmp_obsc": 0,
                "mulled": 0,
                "grids_notes": "Colonial grids",
                "fin_flange": "No",
                "stucco": "Flat",
                "drywall": "Standard",
                "ext_trim": "White",
                "int_trim": "Pine",
                "lift_scaf": 0,
                "wocd": 0,
                "notes": "Test initial measurement"
            },
            {
                "room": "Kitchen",
                "floor": 1,
                "quantity": 1,
                "width": 36.0,
                "height": 48.0,
                "type": "Casement",
                "tmp_obsc": 1,
                "mulled": 0,
                "grids_notes": "",
                "fin_flange": "Yes",
                "stucco": "Textured",
                "drywall": "Thick",
                "ext_trim": "Bronze",
                "int_trim": "Oak",
                "lift_scaf": 1,
                "wocd": 0,
                "notes": "Kitchen window"
            }
        ]
    }
    
    try:
        # Initialize database
        db = MeasureSheetDB()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Create new measure sheet
        print("\n🔧 Creating measure sheet with dual measure lines...")
        result = db.create_initial_measure_sheet(test_payload)
        
        if result.get('success'):
            measure_sheet_id = result.get('measure_sheet_id')
            print(f"✅ Created measure sheet ID: {measure_sheet_id}")
            
            # Get the measure sheet data
            measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
            if measure_sheet_data:
                print(f"✅ Retrieved measure sheet data for: {measure_sheet_data['customer_name']}")
                print(f"📊 Found {len(measure_sheet_data['lines'])} total measure lines")
                
                # Show the measure lines by type
                initial_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Initial']
                final_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Final']
                
                print(f"📋 Initial measure lines: {len(initial_lines)}")
                print(f"📋 Final measure lines: {len(final_lines)}")
                
                print("\n📋 Initial Measure Lines:")
                for i, line in enumerate(initial_lines, 1):
                    print(f"   {i}. {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
                
                print("\n📋 Final Measure Lines:")
                for i, line in enumerate(final_lines, 1):
                    print(f"   {i}. {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - Final measurements pending")
                
                # Verify we have the same number of initial and final lines
                if len(initial_lines) == len(final_lines) and len(initial_lines) == len(test_payload['line_items']):
                    print(f"\n✅ SUCCESS! Created {len(initial_lines)} Initial and {len(final_lines)} Final measure lines")
                    print("📊 Each measurement now has both Initial and Final rows in the database")
                else:
                    print(f"\n❌ MISMATCH! Expected {len(test_payload['line_items'])} pairs, got {len(initial_lines)} Initial and {len(final_lines)} Final")
            else:
                print("❌ Could not retrieve measure sheet data!")
        else:
            print(f"❌ Failed to create measure sheet: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_dual_measure_lines() 