#!/usr/bin/env python3
"""
Test script to generate PDF for measure sheet ID 1039 with project specifications
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_specific_measure_sheet_pdf():
    """Test PDF generation for measure sheet ID 1039 with project specifications"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with the specific measure sheet we just created
        measure_sheet_id = "1039"  # Test Customer measure sheet with project specs
        print(f"🔍 Testing PDF generation for measure sheet ID: {measure_sheet_id}")
        
        # Get the measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if measure_sheet_data:
            print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
            print(f"📊 Found {len(measure_sheet_data['lines'])} measurement lines")
            
            # Show the measurement lines
            for i, line in enumerate(measure_sheet_data['lines'], 1):
                print(f"   Line {i}: {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
            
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
                print(f"📧 Check the email attachment to see the updated PDF with project specs")
            else:
                print("❌ PDF generation failed!")
        else:
            print("❌ Could not retrieve measure sheet data!")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_specific_measure_sheet_pdf() 