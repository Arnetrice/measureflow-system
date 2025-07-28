#!/usr/bin/env python3
"""
Test script to generate PDF for Lucky Star's measure sheet (ID: 1042)
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_lucky_star_pdf():
    """Test PDF generation for Lucky Star's measure sheet with final measurements"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with Lucky Star's measure sheet (ID: 1042)
        measure_sheet_id = "1042"
        print(f"🔍 Testing PDF generation for Lucky Star's measure sheet ID: {measure_sheet_id}")
        
        # Get the measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if measure_sheet_data:
            print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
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
                final_width = line.get('final_width')
                final_height = line.get('final_height')
                status = "✅ Completed" if final_width and final_height else "⏳ Pending"
                print(f"   {i}. {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {status}")
                if final_width and final_height:
                    print(f"      Final: {final_width}x{final_height}")
                else:
                    print(f"      Final: NULL x NULL (awaiting installer input)")
            
            # Generate PDF
            print("\n📄 Generating PDF...")
            output_path = "pdfs/test_lucky_star_final.pdf"
            success = pdf_service.generate_measure_sheet_pdf(measure_sheet_data, output_path)
            
            if success and os.path.exists(output_path):
                print(f"✅ PDF generated successfully: {output_path}")
                print(f"📏 File size: {os.path.getsize(output_path)} bytes")
                print(f"📄 This PDF should now show completed final measurements!")
                print(f"📁 PDF saved at: {output_path}")
            else:
                print("❌ PDF generation failed!")
        else:
            print("❌ Could not retrieve measure sheet data!")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_lucky_star_pdf() 