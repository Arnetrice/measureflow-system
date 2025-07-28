#!/usr/bin/env python3
"""
Test script for the create_initial_measure_sheet database method
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def test_create_initial_measure_sheet():
    """Test the create_initial_measure_sheet method directly"""
    
    # Test payload (same structure as the interface sends)
    test_payload = {
        "customer_info": {
            "first_name": "John",
            "last_name": "Smith",
            "email": "john.smith@example.com",
            "phone": "555-123-4567",
            "address": "123 Main Street",
            "city": "Houston",
            "state": "TX",
            "zip": "77001"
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
            "general_notes": "Test measure sheet creation"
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
                "notes": "Opening looks old"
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
                "notes": "New construction"
            }
        ]
    }
    
    try:
        # Create database instance
        db = MeasureSheetDB()
        
        # Test connection first
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test the create method
        print("\n🔧 Testing create_initial_measure_sheet method...")
        result = db.create_initial_measure_sheet(test_payload)
        
        print("\n📋 Result:")
        print(f"Success: {result.get('success', False)}")
        print(f"Message: {result.get('message', 'No message')}")
        
        if result.get('success'):
            print(f"✅ Measure Sheet ID: {result.get('measure_sheet_id')}")
            print(f"✅ Customer ID: {result.get('customer_id')}")
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        # Get database stats to verify
        stats = db.get_database_stats()
        print(f"\n📊 Database Statistics:")
        print(f"   Customers: {stats.get('customers', 0)}")
        print(f"   Measure Sheets: {stats.get('measure_sheets', 0)}")
        print(f"   Measure Lines: {stats.get('measure_lines', 0)}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_create_initial_measure_sheet() 