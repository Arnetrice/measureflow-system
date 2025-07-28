#!/usr/bin/env python3
"""
Test script to verify line item numbers are properly set
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_line_item_numbers():
    """Test that line item numbers are properly set"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Create a test measure sheet with line items
        test_payload = {
            "customer_info": {
                "first_name": "Test",
                "last_name": "Customer",
                "address": "123 Test St",
                "city": "Test City",
                "state": "FL",
                "zip": "12345",
                "phone": "555-123-4567",
                "email": "test@example.com"
            },
            "sheet_metadata": {
                "created_by": "Test User",
                "glass_type": "Clear",
                "frame_color": "White",
                "glass_color": "Clear",
                "frame_type": "Vinyl",
                "lift_scaffold": "No",
                "pool_screen": "No",
                "roof_access": "No",
                "finance": "Cash"
            },
            "line_items": [
                {
                    "room": "Living Room",
                    "type": "Picture",
                    "width": 60.0,
                    "height": 80.0,
                    "quantity": 2,
                    "notes": "Test note 1"
                },
                {
                    "room": "Kitchen",
                    "type": "Single Hung",
                    "width": 30.0,
                    "height": 60.0,
                    "quantity": 1,
                    "notes": "Test note 2"
                },
                {
                    "room": "Bedroom",
                    "type": "Double Hung",
                    "width": 36.0,
                    "height": 72.0,
                    "quantity": 3,
                    "notes": "Test note 3"
                }
            ]
        }
        
        print("📝 Creating test measure sheet...")
        result = db.create_initial_measure_sheet(test_payload)
        
        if result.get("success"):
            measure_sheet_id = result.get("measure_sheet_id")
            print(f"✅ Created measure sheet ID: {measure_sheet_id}")
            
            # Get the measure sheet data
            measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
            if measure_sheet_data:
                print(f"✅ Retrieved measure sheet for: {measure_sheet_data['customer_name']}")
                print(f"📊 Found {len(measure_sheet_data['lines'])} total measure lines")
                
                # Show all lines with their line item numbers
                print("\n📋 All Measure Lines:")
                for line in measure_sheet_data['lines']:
                    print(f"   Line Item #{line.get('line_item_number', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - Type: {line.get('measure_type', 'N/A')}")
                
                # Show only Initial lines
                initial_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Initial']
                print(f"\n📋 Initial Measure Lines ({len(initial_lines)} found):")
                for line in initial_lines:
                    print(f"   Line Item #{line.get('line_item_number', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')}")
                    print(f"      Initial: {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
                
                # Show only Final lines
                final_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Final']
                print(f"\n📋 Final Measure Lines ({len(final_lines)} found):")
                for line in final_lines:
                    print(f"   Line Item #{line.get('line_item_number', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')}")
                    print(f"      Initial: {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
                    print(f"      Final: {line.get('final_width', 'NULL')}x{line.get('final_height', 'NULL')}")
                
                # Generate PDF to verify line numbers
                print("\n📄 Generating PDF to verify line numbers...")
                output_path = f"pdfs/test_line_item_numbers_{measure_sheet_id}.pdf"
                success = pdf_service.generate_measure_sheet_pdf(measure_sheet_data, output_path)
                
                if success and os.path.exists(output_path):
                    print(f"✅ PDF generated successfully: {output_path}")
                    print(f"📏 File size: {os.path.getsize(output_path)} bytes")
                    print(f"📄 Check the PDF to see the line item numbers!")
                else:
                    print("❌ PDF generation failed!")
                
                # Also generate initial measure PDF
                print("\n📄 Generating Initial Measure PDF...")
                initial_pdf_path = pdf_service.generate_initial_measure_sheet_pdf(measure_sheet_id)
                if initial_pdf_path and os.path.exists(initial_pdf_path):
                    print(f"✅ Initial PDF generated: {initial_pdf_path}")
                    print(f"📏 File size: {os.path.getsize(initial_pdf_path)} bytes")
                else:
                    print("❌ Initial PDF generation failed!")
                
            else:
                print("❌ Could not retrieve measure sheet data!")
        else:
            print(f"❌ Failed to create measure sheet: {result.get('error', 'Unknown error')}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_line_item_numbers() 