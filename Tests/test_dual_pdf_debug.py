#!/usr/bin/env python3
"""
Test script to debug dual PDF generation issue
"""

import sys
import os
import time
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB
from core.pdf.measure_sheet_pdf import MeasureSheetPDF

def test_dual_pdf_debug():
    """Test to debug dual PDF generation"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        pdf_service = MeasureSheetPDF()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with measure sheet ID 1045 (Rhonda Swilley)
        measure_sheet_id = "1045"
        print(f"🔍 Testing dual PDF debug for measure sheet ID: {measure_sheet_id}")
        
        # Get the current measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if not measure_sheet_data:
            print("❌ Could not retrieve measure sheet data!")
            return
        
        print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
        
        # Show current final measurements
        final_lines = [line for line in measure_sheet_data['lines'] if line.get('measure_type') == 'Final']
        print(f"📋 Found {len(final_lines)} final measure lines")
        
        print("\n📋 Current Final Measure Lines:")
        for i, line in enumerate(final_lines, 1):
            final_width = line.get('final_width')
            final_height = line.get('final_height')
            status = "✅ Completed" if final_width and final_height else "⏳ Pending"
            print(f"   {i}. Line Item #{line.get('line_item_number')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {status}")
            if final_width and final_height:
                print(f"      Final: {final_width}x{final_height}")
            else:
                print(f"      Final: NULL x NULL")
        
        # Simulate multiple rapid submissions
        print("\n🔄 Simulating multiple rapid submissions...")
        
        test_measurements = []
        for line in final_lines:
            if line.get('final_width') and line.get('final_height'):
                test_measurements.append({
                    "line_id": line['line_id'],
                    "final_width": line['final_width'],
                    "final_height": line['final_height'],
                    "final_quantity": line.get('final_quantity', 1),
                    "final_notes": line.get('final_notes', '')
                })
        
        print(f"📊 Submitting {len(test_measurements)} final measurements...")
        
        # Simulate the API call multiple times
        for i in range(3):
            print(f"\n🔄 Submission #{i+1}:")
            
            test_data = {
                "submitted_by": f"Test Installer {i+1}",
                "measurements": test_measurements
            }
            
            print(f"📋 Test data: {test_data}")
            
            # Test the database update directly
            success_count = 0
            for measurement in test_measurements:
                success = db.update_final_measurements(
                    measure_id=measure_sheet_id,
                    line_id=measurement["line_id"],
                    final_width=measurement.get("final_width"),
                    final_height=measurement.get("final_height"),
                    final_quantity=measurement.get("final_quantity"),
                    final_notes=measurement.get("final_notes", "")
                )
                if success:
                    success_count += 1
                    print(f"✅ Updated line {measurement['line_id']}")
                else:
                    print(f"❌ Failed to update line {measurement['line_id']}")
            
            print(f"📊 Successfully updated {success_count} measurements")
            
            # Generate PDF
            print(f"📄 Generating PDF #{i+1}...")
            output_path = f"pdfs/test_dual_pdf_debug_{i+1}.pdf"
            success = pdf_service.generate_measure_sheet_pdf(measure_sheet_data, output_path)
            
            if success and os.path.exists(output_path):
                print(f"✅ PDF #{i+1} generated successfully: {output_path}")
                print(f"📏 File size: {os.path.getsize(output_path)} bytes")
            else:
                print("❌ PDF generation failed!")
            
            # Small delay between submissions
            time.sleep(1)
        
        print(f"\n📊 Summary:")
        print(f"   Total submissions simulated: 3")
        print(f"   PDFs generated: Check the pdfs/ directory")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_dual_pdf_debug() 