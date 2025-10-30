"""Test API response for measure sheet 1080"""
import requests
import json

# Test the API endpoint
url = "http://localhost:5000/api/measure-sheets/1080/line-items"

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"\nResponse:")

    if response.status_code == 200:
        data = response.json()
        print(f"Number of line items: {len(data)}")

        if len(data) > 0:
            print(f"\nFirst line item:")
            print(json.dumps(data[0], indent=2))

            print(f"\nLast line item:")
            print(json.dumps(data[-1], indent=2))
        else:
            print("No line items returned!")
    else:
        print(response.text)

except Exception as e:
    print(f"Error: {e}")
