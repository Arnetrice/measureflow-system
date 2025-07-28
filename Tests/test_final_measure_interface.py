#!/usr/bin/env python3
"""
Test script to verify final measure interface can access Final measure lines
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def test_final_measure_interface():
    """Test that final measure interface can access Final measure lines"""
    
    try:
        # Initialize database
        db = MeasureSheetDB()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with the measure sheet we just created (ID: 1041)
        measure_sheet_id = "1041"
        print(f"🔍 Testing final measure interface for measure sheet ID: {measure_sheet_id}")
        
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
            
            print("\n📋 Initial Measure Lines (for reference):")
            for i, line in enumerate(initial_lines, 1):
                print(f"   {i}. {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {line.get('initial_width', 0)}x{line.get('initial_height', 0)}")
            
            print("\n📋 Final Measure Lines (for installer to fill):")
            for i, line in enumerate(final_lines, 1):
                final_width = line.get('final_width')
                final_height = line.get('final_height')
                status = "✅ Completed" if final_width and final_height else "⏳ Pending"
                print(f"   {i}. {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - {status}")
                if final_width and final_height:
                    print(f"      Final: {final_width}x{final_height}")
                else:
                    print(f"      Final: NULL x NULL (awaiting installer input)")
            
            # Test the update_final_measurements method
            if final_lines:
                first_final_line = final_lines[0]
                line_id = first_final_line.get('line_id')
                room = first_final_line.get('room')
                
                print(f"\n🧪 Testing update_final_measurements for line {line_id} ({room})...")
                
                # Update the first final line with test data
                success = db.update_final_measurements(
                    measure_id=measure_sheet_id,
                    line_id=line_id,
                    final_width=50.5,
                    final_height=75.0,
                    final_quantity=2,
                    final_notes="Test final measurement"
                )
                
                if success:
                    print(f"✅ Successfully updated final measurements for {room}")
                    
                    # Verify the update
                    updated_data = db.get_measure_sheet_by_id(measure_sheet_id)
                    updated_final_lines = [line for line in updated_data['lines'] if line.get('measure_type') == 'Final']
                    updated_line = next((line for line in updated_final_lines if line.get('line_id') == line_id), None)
                    
                    if updated_line:
                        final_width = updated_line.get('final_width')
                        final_height = updated_line.get('final_height')
                        if final_width and final_height:
                            print(f"✅ Verified: {room} final measurements = {final_width}x{final_height}")
                        else:
                            print(f"❌ Update not reflected in data")
                    else:
                        print(f"❌ Could not find updated line")
                else:
                    print(f"❌ Failed to update final measurements")
            else:
                print("❌ No final measure lines found to test")
            
        else:
            print("❌ Could not retrieve measure sheet data!")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_final_measure_interface() 