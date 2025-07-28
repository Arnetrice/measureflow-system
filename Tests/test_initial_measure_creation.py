#!/usr/bin/env python3
"""
Test script for Initial Measure Sheet Creation
Tests the complete flow of creating an initial measure sheet
"""

import requests
import json

def test_create_initial_measure_sheet():
    """Test the initial measure sheet creation endpoint"""
    
    # Test payload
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
        "manufacturers": ["CWS", "PGT", "Provia"],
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
        # Make the API call
        response = requests.post(
            'http://localhost:8000/api/measure-sheet/create',
            headers={'Content-Type': 'application/json'},
            json=test_payload
        )
        
        print("Response Status:", response.status_code)
        print("Response Headers:", response.headers)
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ API Response:")
            print(json.dumps(result, indent=2))
            
            if result.get('success'):
                print(f"\n🎉 SUCCESS! Measure sheet created with ID: {result.get('measure_sheet_id')}")
                print(f"Customer ID: {result.get('customer_id')}")
                print(f"Message: {result.get('message')}")
            else:
                print(f"\n❌ FAILED: {result.get('message')}")
                if result.get('error'):
                    print(f"Error details: {result.get('error')}")
        else:
            print(f"\n❌ HTTP Error: {response.status_code}")
            print("Response text:", response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Initial Measure Sheet Creation")
    print("=" * 50)
    test_create_initial_measure_sheet() 