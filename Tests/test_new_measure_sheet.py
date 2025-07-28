#!/usr/bin/env python3
"""
Test script to create a new measure sheet with actual data and generate PDF
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_new_measure_sheet_with_data():
    """Create a new measure sheet with actual data and test PDF generation"""
    
    # Test payload with actual data
    test_payload = {
        "customer_info": {
            "first_name": "Cathy",
            "last_name": "Soxs",
            "email": "cathy2@chimeny.com",
            "phone": "4587412365",
            "address": "7412 No Hassle Way",
            "city": "Leopard",
            "state": "FL",
            "zip": "74895"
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
            "general_notes": "Test measure sheet with actual data"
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
            },
            {
                "room": "Master Bedroom",
                "floor": 2,
                "quantity": 1,
                "width": 60.0,
                "height": 48.0,
                "type": "Picture Window",
                "tmp_obsc": 0,
                "mulled": 0,
                "grids_notes": "",
                "fin_flange": "No",
                "stucco": "Flat",
                "drywall": "Standard",
                "ext_trim": "White",
                "int_trim": "White",
                "lift_scaf": 0,
                "wocd": 0,
                "notes": "Large picture window"
            }
        ]
    }
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Create new measure sheet
        print("\n🔧 Creating new measure sheet with actual data...")
        result = db.create_initial_measure_sheet(test_payload)
        
        if result.get('success'):
            measure_sheet_id = result.get('measure_sheet_id')
            print(f"✅ Created measure sheet ID: {measure_sheet_id}")
            
            # Get the measure sheet data
            measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
            if measure_sheet_data:
                print(f"✅ Retrieved measure sheet data for: {measure_sheet_data['customer_name']}")
                print(f"📊 Found {len(measure_sheet_data['lines'])} measurement lines")
                
                # Show the measurement lines
                for i, line in enumerate(measure_sheet_data['lines'], 1):
                    print(f"   Line {i}: {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
                
                # Generate PDF
                print("\n📄 Generating PDF...")
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id)
                
                if pdf_path and os.path.exists(pdf_path):
                    print(f"✅ PDF generated successfully: {pdf_path}")
                    print(f"📏 File size: {os.path.getsize(pdf_path)} bytes")
                    print(f"📄 PDF should now show populated measurements and project specifications")
                    print(f"📧 You can check the email attachment to see the updated PDF")
                else:
                    print("❌ PDF generation failed!")
            else:
                print("❌ Could not retrieve measure sheet data!")
        else:
            print(f"❌ Failed to create measure sheet: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_measure_sheet_with_data() 