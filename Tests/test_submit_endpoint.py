#!/usr/bin/env python3
"""
Test script to directly test the submit-final endpoint
"""

import requests
import json

def test_submit_endpoint():
    """Test the submit-final endpoint directly"""
    print("=== Testing Submit-Final Endpoint ===")
    
    # Test data
    test_data = {
        "submitted_by": "Test Installer",
        "measurements": [
            {
                "line_id": 170,  # Use an actual line ID from your database
                "final_width": 56.5,
                "final_height": 76.5,
                "final_quantity": 2,
                "final_notes": "Test measurement from script"
            }
        ]
    }
    
    try:
        # Test the endpoint
        response = requests.post(
            "http://localhost:8000/api/measure-sheet/1008/submit-final",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Success: {result.get('success')}")
            print(f"Message: {result.get('message')}")
            print(f"Email Sent: {result.get('email_sent')}")
            print(f"PDF Generated: {result.get('pdf_generated')}")
        else:
            print(f"Error: {response.status_code}")
            
    except Exception as e:
        print(f"Error testing endpoint: {e}")

if __name__ == "__main__":
    test_submit_endpoint() 