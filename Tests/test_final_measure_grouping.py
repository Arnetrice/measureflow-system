#!/usr/bin/env python3
"""
Test script to verify final measure interface grouping with line item numbers
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.measure_sheet_db import MeasureSheetDB

def test_final_measure_grouping():
    """Test that final measure interface properly handles line item numbers"""
    
    try:
        # Initialize services
        db = MeasureSheetDB()
        
        # Test connection
        if not db.test_connection():
            print("❌ Database connection failed!")
            return
        
        print("✅ Database connection successful!")
        
        # Test with measure sheet ID 1045 (Rhonda Swilley)
        measure_sheet_id = "1045"
        print(f"🔍 Testing final measure grouping for measure sheet ID: {measure_sheet_id}")
        
        # Get the measure sheet data
        measure_sheet_data = db.get_measure_sheet_by_id(measure_sheet_id)
        if not measure_sheet_data:
            print("❌ Could not retrieve measure sheet data!")
            return
        
        print(f"✅ Found measure sheet for: {measure_sheet_data['customer_name']}")
        print(f"📊 Found {len(measure_sheet_data['lines'])} total measure lines")
        
        # Show all lines with their line item numbers
        print("\n📋 All Measure Lines:")
        for line in measure_sheet_data['lines']:
            print(f"   Line Item #{line.get('line_item_number', 'N/A')} - {line.get('room', 'N/A')} - {line.get('window_type', 'N/A')} - Type: {line.get('measure_type', 'N/A')}")
            if line.get('final_width') and line.get('final_height'):
                print(f"      ✅ Final: {line.get('final_width')}x{line.get('final_height')}")
            else:
                print(f"      ⏳ Final: NULL x NULL")
        
        # Simulate the grouping logic from the frontend
        print("\n🔍 Simulating frontend grouping logic:")
        grouped_lines = {}
        
        for line in measure_sheet_data['lines']:
            # Use the new grouping key that includes line_item_number
            key = f"{line.get('room', '')}-{line.get('window_type', '')}-{line.get('line_item_number', '')}"
            print(f"   Processing line {line.get('line_id')} (item #{line.get('line_item_number')}): {line.get('room')} - {line.get('window_type')}")
            print(f"   Grouping key: '{key}'")
            
            if key not in grouped_lines:
                grouped_lines[key] = {
                    'room': line.get('room'),
                    'window_type': line.get('window_type'),
                    'line_item_number': line.get('line_item_number'),
                    'line_id': line.get('line_id'),
                    'initial_width': None,
                    'initial_height': None,
                    'final_width': None,
                    'final_height': None
                }
            
            # Merge data from this line
            item = grouped_lines[key]
            
            # Use initial measurements if they exist
            if line.get('initial_width') and line.get('initial_height'):
                item['initial_width'] = line.get('initial_width')
                item['initial_height'] = line.get('initial_height')
            
            # Use final measurements if they exist
            if line.get('final_width') and line.get('final_height'):
                item['final_width'] = line.get('final_width')
                item['final_height'] = line.get('final_height')
                item['line_id'] = line.get('line_id')  # Use the line with final measurements
        
        print(f"\n📊 Grouped items ({len(grouped_lines)} unique combinations):")
        for key, item in grouped_lines.items():
            status = "✅ Completed" if item['final_width'] and item['final_height'] else "⏳ Pending"
            print(f"   Line Item #{item['line_item_number']} - {item['room']} - {item['window_type']} - {status}")
            if item['initial_width'] and item['initial_height']:
                print(f"      Initial: {item['initial_width']}x{item['initial_height']}")
            if item['final_width'] and item['final_height']:
                print(f"      Final: {item['final_width']}x{item['final_height']}")
        
        # Show what the PDF would display
        print(f"\n📄 PDF would display these lines:")
        pdf_lines = []
        for item in grouped_lines.values():
            if item['final_width'] and item['final_height']:
                pdf_lines.append({
                    'line_number': item['line_item_number'],
                    'room': item['room'],
                    'type': item['window_type'],
                    'width': item['final_width'],
                    'height': item['final_height']
                })
        
        for line in pdf_lines:
            print(f"   Line #{line['line_number']} - {line['room']} - {line['type']} - {line['width']}x{line['height']}")
        
        print(f"\n📊 Summary:")
        print(f"   Total lines in database: {len(measure_sheet_data['lines'])}")
        print(f"   Unique combinations: {len(grouped_lines)}")
        print(f"   Lines with final measurements: {len(pdf_lines)}")
        
    except Exception as e:
        print(f"❌ Test failed with exception: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_final_measure_grouping() 