#!/usr/bin/env python3
"""
Test script to create a measure sheet with project specifications and verify PDF generation
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_project_specifications():
    """Test creating measure sheet with project specifications"""
    
    # Test payload with project specifications
    test_payload = {
        "customer_info": {
            "first_name": "Test",
            "last_name": "Customer",
            "email": "test@example.com",
            "phone": "555-123-4567",
            "address": "123 Test Street",
            "city": "Test City",
            "state": "FL",
            "zip": "12345"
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
            "general_notes": "Test with project specifications"
        },
        "line_items": [
            {
                "room": "Living Room",
                "floor": 1,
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
                "notes": "Test window with project specs"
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
        print("\n🔧 Creating new measure sheet with project specifications...")
        result = db.create_initial_measure_sheet(test_payload)
        
        if result.get('success'):
            measure_sheet_id = result.get('measure_sheet_id')
            print(f"✅ Created measure sheet ID: {measure_sheet_id}")
            
            # Get the measure sheet data
            measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
            if measure_sheet_data:
                print(f"✅ Retrieved measure sheet data for: {measure_sheet_data['customer_name']}")
                print(f"📊 Found {len(measure_sheet_data['lines'])} measurement lines")
                
                # Show project specifications
                print("\n📋 Project Specifications:")
                print(f"   Glass Type: {measure_sheet_data.get('glass_type', 'N/A')}")
                print(f"   Frame Color: {measure_sheet_data.get('frame_color', 'N/A')}")
                print(f"   Glass Color: {measure_sheet_data.get('glass_color', 'N/A')}")
                print(f"   Frame Type: {measure_sheet_data.get('frame_type', 'N/A')}")
                print(f"   Lift/Scaffold: {measure_sheet_data.get('lift_scaffold', 'N/A')}")
                print(f"   Pool Screen: {measure_sheet_data.get('pool_screen', 'N/A')}")
                print(f"   Roof Access: {measure_sheet_data.get('roof_access', 'N/A')}")
                print(f"   Finance: {measure_sheet_data.get('finance', 'N/A')}")
                
                # Generate PDF
                print("\n📄 Generating PDF...")
                pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id)
                
                if pdf_path and os.path.exists(pdf_path):
                    print(f"✅ PDF generated successfully: {pdf_path}")
                    print(f"📏 File size: {os.path.getsize(pdf_path)} bytes")
                    print(f"📄 This PDF should now show populated project specifications!")
                    print(f"📁 PDF saved at: {pdf_path}")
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
    test_project_specifications() 