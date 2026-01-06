"""
Pytest Configuration and Shared Fixtures
Provides common setup, teardown, and utilities for all tests
"""

import pytest
import requests
import os
from datetime import datetime
from typing import Dict, Generator
import sys

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Configuration
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
AUTH_USER = os.getenv("AUTH_USER", "test_user")
AUTH_PASS = os.getenv("AUTH_PASS", "test_pass")

# Test data tracking
TEST_MEASURE_SHEETS = []
TEST_BACKUPS = []


@pytest.fixture(scope="session")
def base_url() -> str:
    """Base URL for API endpoints"""
    return BASE_URL


@pytest.fixture(scope="session")
def api_headers() -> Dict[str, str]:
    """Common headers for API requests"""
    return {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


@pytest.fixture(scope="function")
def test_customer_data() -> Dict:
    """Sample customer data for testing"""
    return {
        "customer_name": "Test Customer",
        "customer_email": "test@example.com",
        "customer_phone": "555-1234",
        "address": "123 Test Street",
        "city": "Los Angeles",
        "state": "CA",
        "zip": "90001"
    }


@pytest.fixture(scope="function")
def test_measure_sheet_data(test_customer_data) -> Dict:
    """Complete measure sheet data for testing"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return {
        "project_number": f"P-{timestamp[-5:]}",
        "created_by": "Test User",
        **test_customer_data,
        "manufacturers": ["Aldora"],
        "includes_windows": True,
        "includes_sgd": False,
        "includes_swing_door": False,
        "includes_spec_door": False,
        "window_same_material": True,
        "default_window_same_material": "Vinyl",
        "general_notes": "Test measure sheet"
    }


@pytest.fixture(scope="function")
def test_line_item_window() -> Dict:
    """Sample window line item"""
    return {
        "product_type": "Windows",
        "unit_type": "Casement",
        "floor": "1",
        "room": "Living Room",
        "location": "Front",
        "quantity": 1,
        "width_initial": 36.5,
        "height_initial": 48.0,
        "material": "Vinyl",
        "glass_rating": "LE",
        "frame_color": "White",
        "grid_type": "None",
        "notes": "Test window"
    }


@pytest.fixture(scope="function")
def test_line_item_sgd() -> Dict:
    """Sample sliding glass door line item"""
    return {
        "product_type": "Sliding Glass Door",
        "unit_type": "Slider",
        "floor": "1",
        "room": "Living Room",
        "location": "Back",
        "quantity": 1,
        "width_initial": 72.0,
        "height_initial": 80.0,
        "material": "Vinyl",
        "glass_rating": "LE",
        "frame_color": "White",
        "hardware_finish": "Satin Nickel",
        "notes": "Test SGD"
    }


@pytest.fixture(scope="function")
def test_line_item_swing_door() -> Dict:
    """Sample swing door line item"""
    return {
        "product_type": "Swing Door",
        "unit_type": "Single",
        "floor": "1",
        "room": "Entry",
        "location": "Front",
        "quantity": 1,
        "width_initial": 36.0,
        "height_initial": 80.0,
        "prefinish": "Smooth",
        "hardware_finish": "Satin Nickel",
        "bore_prep": "Standard",
        "notes": "Test swing door"
    }


@pytest.fixture(scope="function")
def created_measure_sheet(base_url, api_headers, test_measure_sheet_data) -> Generator[Dict, None, None]:
    """
    Create a measure sheet for testing and clean up after
    Returns the created measure sheet data
    """
    # Create measure sheet
    response = requests.post(
        f"{base_url}/api/measure-sheet",
        json=test_measure_sheet_data,
        headers=api_headers
    )
    
    if response.status_code in [200, 201]:
        measure_sheet = response.json()
        measure_id = measure_sheet.get("measure_sheet_id")
        TEST_MEASURE_SHEETS.append(measure_id)
        yield measure_sheet
    else:
        pytest.fail(f"Failed to create test measure sheet: {response.status_code} - {response.text}")
    
    # Cleanup is optional - you may want to keep test data for inspection


@pytest.fixture(scope="function")
def finalized_measure_sheet(base_url, api_headers, created_measure_sheet, test_line_item_window) -> Dict:
    """
    Create and finalize a measure sheet with at least one line item
    """
    measure_id = created_measure_sheet.get("measure_sheet_id")
    
    # Add a line item
    line_item_data = {
        **test_line_item_window,
        "measure_sheet_id": measure_id
    }
    
    requests.post(
        f"{base_url}/api/measure-sheet/{measure_id}/line",
        json=line_item_data,
        headers=api_headers
    )
    
    # Finalize the measure sheet
    finalize_response = requests.post(
        f"{base_url}/api/measure-sheet/{measure_id}/finalize",
        headers=api_headers
    )
    
    if finalize_response.status_code == 200:
        return finalize_response.json()
    else:
        pytest.fail(f"Failed to finalize measure sheet: {finalize_response.status_code}")


@pytest.fixture(scope="function")
def measure_with_final_measurements(base_url, api_headers, finalized_measure_sheet) -> Dict:
    """
    Create a measure sheet with completed final measurements
    """
    measure_id = finalized_measure_sheet.get("measure_sheet_id")
    
    # Get line items
    lines_response = requests.get(
        f"{base_url}/api/measure-sheet/{measure_id}/lines",
        headers=api_headers
    )
    
    lines = lines_response.json().get("data", [])
    
    # Add final measurements
    measurements = []
    for line in lines:
        measurements.append({
            "line_id": line["line_id"],
            "final_width": line["width_initial"] + 0.5,
            "final_height": line["height_initial"] + 0.5,
            "stucco": "Yes",
            "fin_flange": "Yes"
        })
    
    # Submit final measurements
    final_response = requests.post(
        f"{base_url}/api/measure-sheet/{measure_id}/final-measurements",
        json={"measurements": measurements, "is_draft": False},
        headers=api_headers
    )
    
    if final_response.status_code == 200:
        return final_response.json()
    else:
        pytest.fail(f"Failed to submit final measurements: {final_response.status_code}")


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_data():
    """
    Session-level fixture to clean up test data after all tests complete
    """
    yield
    
    # Optional: Clean up test measure sheets
    # You can implement cleanup logic here if needed
    print(f"\n✅ Test session complete. Created {len(TEST_MEASURE_SHEETS)} measure sheets for testing.")


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "smoke: mark test as smoke test (quick validation)"
    )
    config.addinivalue_line(
        "markers", "regression: mark test as regression test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "validation: mark test as validation test"
    )
    config.addinivalue_line(
        "markers", "dashboard: mark test as dashboard-related"
    )
    config.addinivalue_line(
        "markers", "backup: mark test as backup/restore related"
    )


def pytest_html_report_title(report):
    """Customize HTML report title"""
    report.title = "STH ERP - Measure Sheet Test Report"











