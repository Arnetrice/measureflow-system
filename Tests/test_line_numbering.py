#!/usr/bin/env python3
"""
Test script to debug line numbering in final measurements PDF
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_line_numbering():
    """Test line numbering in final measurements PDF"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with measure sheet ID 1043 (Sharon Moore)
        measure_sheet_id = "1043"
        print(f"🔍 Testing line numbering for measure sheet ID: {measure_sheet_id}")
        
        # Get the measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if not measure_sheet_data:
            print("❌ Could not retrieve measure sheet data!")
            return
        
        print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
        print(f"📊 Found {len(measure_sheet_data['lines'])} total measure lines")
        
        # Show all lines with their database line_id
        print("\n📋 All Measure Lines (with database line_id):")
        for i, line in enumerate(measure_sheet_data['lines'], 1):
            print(f"   {i}. DB line_id: {line.get('line_id', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - Type: {line.get('measure_type', 'N/A')}")
        
        # Show only Final lines
        final_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Final']
        print(f"\n📋 Final Measure Lines ({len(final_lines)} found):")
        for i, line in enumerate(final_lines, 1):
            final_width = line.get('final_width')
            final_height = line.get('final_height')
            status = "✅ Completed" if final_width and final_height else "⏳ Pending"
            print(f"   {i}. DB line_id: {line.get('line_id', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {status}")
            if final_width and final_height:
                print(f"      Final: {final_width}x{final_height}")
        
        # Show only Initial lines
        initial_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Initial']
        print(f"\n📋 Initial Measure Lines ({len(initial_lines)} found):")
        for i, line in enumerate(initial_lines, 1):
            initial_width = line.get('initial_width')
            initial_height = line.get('initial_height')
            status = "✅ Has Data" if initial_width and initial_height else "⏳ No Data"
            print(f"   {i}. DB line_id: {line.get('line_id', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {status}")
            if initial_width and initial_height:
                print(f"      Initial: {initial_width}x{initial_height}")
        
        # Simulate the PDF generation logic
        print("\n🔍 Simulating PDF generation logic:")
        lines = measure_sheet_data.get('lines', [])
        table_data = []
        
        print("   Processing lines for Final Measurements table:")
        for i, line in enumerate(lines, 1):
            if line.get('measure_type') == 'Final' and line.get('final_width') and line.get('final_height'):
                row = [
                    str(i),  # This is the line number that appears in PDF
                    line.get('room', 'N/A'),
                    line.get('window_type', 'N/A'),
                    f"{line.get('final_width', 0):.2f}",
                    f"{line.get('final_height', 0):.2f}",
                    str(line.get('final_quantity', 0)),
                    line.get('final_notes', '')
                ]
                table_data.append(row)
                print(f"      Line #{i}: {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} (DB line_id: {line.get('line_id', 'N/A')})")
        
        print(f"\n📊 Final table will have {len(table_data)} rows")
        for i, row in enumerate(table_data, 1):
            print(f"   Row {i}: Line #{row[0]} - {row[1]} - {row[2]}")
        
        # Generate PDF to see the actual result
        print("\n📄 Generating PDF to verify line numbering...")
        output_path = "pdfs/test_line_numbering.pdf"
        success = pdf_service.generate_measure_sheet_pdf(measure_sheet_data, output_path)
        
        if success and os.path.exists(output_path):
            print(f"✅ PDF generated successfully: {output_path}")
            print(f"📏 File size: {os.path.getsize(output_path)} bytes")
            print(f"📄 Check the PDF to see the actual line numbers!")
        else:
            print("❌ PDF generation failed!")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_line_numbering() 