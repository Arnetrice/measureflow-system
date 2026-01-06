"""
Test Suite: Basic Functionality (Tests 1-5)
Coverage: Create, finalize, access, save, and submit measure sheets
"""

import pytest
import requests
from datetime import datetime


@pytest.mark.smoke
@pytest.mark.regression
class TestBasicFunctionality:
    """Tests 1-5: Basic measure sheet workflow"""
    
    def test_01_create_new_initial_measure_sheet(self, base_url, api_headers, test_measure_sheet_data):
        """
        Test 1: Create New Initial Measure Sheet
        Verify measure sheet starts with Draft status and Not Started final status
        """
        # Arrange
        project_number = f"P-{datetime.now().strftime('%H%M%S')}"
        test_measure_sheet_data["project_number"] = project_number
        
        # Act
        response = requests.post(
            f"{base_url}/api/measure-sheet",
            json=test_measure_sheet_data,
            headers=api_headers
        )
        
        # Assert
        assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}"
        data = response.json()
        
        assert data.get("measure_status") == "Draft", "Initial status should be Draft"
        assert data.get("final_measure_status") == "Not Started", "Final status should be Not Started"
        assert data.get("project_number") == project_number
        
        # Verify on dashboard
        dashboard_response = requests.get(f"{base_url}/api/dashboard/stats", headers=api_headers)
        assert dashboard_response.status_code == 200
        stats = dashboard_response.json().get("data", {})
        assert stats.get("initial_draft") >= 1, "Should show at least 1 draft"
    
    
    def test_02_finalize_initial_measure_sheet(self, base_url, api_headers, created_measure_sheet, test_line_item_window):
        """
        Test 2: Finalize Initial Measure Sheet
        Verify status changes to Finalized and status history is recorded
        """
        # Arrange
        measure_id = created_measure_sheet.get("measure_sheet_id")
        
        # Add at least one line item (required for finalization)
        line_item_data = {**test_line_item_window, "measure_sheet_id": measure_id}
        line_response = requests.post(
            f"{base_url}/api/measure-sheet/{measure_id}/line",
            json=line_item_data,
            headers=api_headers
        )
        assert line_response.status_code in [200, 201], "Line item should be added"
        
        # Act - Finalize the measure sheet
        finalize_response = requests.post(
            f"{base_url}/api/measure-sheet/{measure_id}/finalize",
            headers=api_headers
        )
        
        # Assert
        assert finalize_response.status_code == 200, "Finalization should succeed"
        data = finalize_response.json()
        assert data.get("measure_status") == "Finalized", "Status should be Finalized"
        
        # Verify status history
        history_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/status-history",
            headers=api_headers
        )
        assert history_response.status_code == 200
        history = history_response.json().get("data", [])
        
        # Should have transition from Draft to Finalized
        transitions = [h for h in history if h.get("status_type") == "initial"]
        assert len(transitions) >= 1, "Should have at least one status transition"
        assert any(h.get("new_status") == "Finalized" for h in transitions)
    
    
    def test_03_access_final_measure_for_finalized_sheet(self, base_url, api_headers, finalized_measure_sheet):
        """
        Test 3: Access Final Measure for Finalized Sheet
        Verify final_measure_status changes to In Progress when accessed
        """
        # Arrange
        measure_id = finalized_measure_sheet.get("measure_sheet_id")
        project_number = finalized_measure_sheet.get("project_number")
        
        # Act - Search for measure sheet on final measure page
        search_response = requests.get(
            f"{base_url}/api/search/final-measure/{project_number}",
            headers=api_headers
        )
        
        # Assert
        assert search_response.status_code == 200, "Search should succeed"
        data = search_response.json()
        assert data.get("success") == True, "Search should be successful"
        
        # Verify status changed to In Progress
        measure_data = data.get("data", {})
        assert measure_data.get("final_measure_status") == "In Progress", "Should auto-transition to In Progress"
        
        # Verify status history shows the transition
        history_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/status-history?status_type=final",
            headers=api_headers
        )
        assert history_response.status_code == 200
        history = history_response.json().get("data", [])
        
        # Should have transition to In Progress
        assert any(
            h.get("new_status") == "In Progress" and h.get("changed_by") == "System" 
            for h in history
        ), "Should have system-triggered transition to In Progress"
    
    
    def test_04_save_final_measure_as_draft(self, base_url, api_headers, finalized_measure_sheet):
        """
        Test 4: Save Final Measure as Draft
        Verify partial measurements can be saved and status remains In Progress
        """
        # Arrange
        measure_id = finalized_measure_sheet.get("measure_sheet_id")
        
        # Get line items
        lines_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/lines",
            headers=api_headers
        )
        lines = lines_response.json().get("data", [])
        assert len(lines) > 0, "Should have at least one line item"
        
        # Prepare partial measurements (only width, no height)
        measurements = [{
            "line_id": lines[0]["line_id"],
            "final_width": 36.5,
            "final_height": None,
            "stucco": None,
            "fin_flange": None
        }]
        
        # Act - Save as draft
        save_response = requests.post(
            f"{base_url}/api/measure-sheet/{measure_id}/final-measurements",
            json={"measurements": measurements, "is_draft": True},
            headers=api_headers
        )
        
        # Assert
        assert save_response.status_code == 200, "Draft save should succeed"
        data = save_response.json()
        assert data.get("success") == True
        
        # Verify data persists
        verify_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/lines",
            headers=api_headers
        )
        verify_lines = verify_response.json().get("data", [])
        assert verify_lines[0].get("final_width") == 36.5, "Final width should be saved"
        assert verify_lines[0].get("final_height") is None, "Final height should still be empty"
        
        # Verify status is still In Progress (NOT Completed)
        sheet_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}",
            headers=api_headers
        )
        sheet_data = sheet_response.json().get("data", {})
        assert sheet_data.get("final_measure_status") == "In Progress", "Should remain In Progress"
    
    
    def test_05_submit_complete_final_measurements(self, base_url, api_headers, finalized_measure_sheet):
        """
        Test 5: Submit Complete Final Measurements
        Verify status changes to Completed and history is recorded
        """
        # Arrange
        measure_id = finalized_measure_sheet.get("measure_sheet_id")
        
        # Get line items
        lines_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/lines",
            headers=api_headers
        )
        lines = lines_response.json().get("data", [])
        
        # Prepare complete measurements for all items
        measurements = []
        for line in lines:
            measurement = {
                "line_id": line["line_id"],
                "final_width": line.get("width_initial", 36.0) + 0.5,
                "final_height": line.get("height_initial", 48.0) + 0.5,
                "stucco": "Yes",
                "fin_flange": "Yes"
            }
            
            # Add depth fields based on unit type
            if line.get("product_type") == "Sliding Glass Door":
                measurement["track_depth"] = 4.5
            elif line.get("product_type") in ["Swing Door", "Specialty Door"]:
                measurement["frame_depth"] = 6.75
                
            measurements.append(measurement)
        
        payload = {
            "measurements": measurements,
            "is_draft": False,
            "final_notes": "Test completion - all measurements verified"
        }
        
        # Act - Submit final measurements
        submit_response = requests.post(
            f"{base_url}/api/measure-sheet/{measure_id}/final-measurements",
            json=payload,
            headers=api_headers
        )
        
        # Assert
        assert submit_response.status_code == 200, f"Submission should succeed: {submit_response.text}"
        data = submit_response.json()
        assert data.get("success") == True
        
        # Verify status changed to Completed
        sheet_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}",
            headers=api_headers
        )
        sheet_data = sheet_response.json().get("data", {})
        assert sheet_data.get("final_measure_status") == "Completed", "Should be marked as Completed"
        
        # Verify status history
        history_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/status-history?status_type=final",
            headers=api_headers
        )
        history = history_response.json().get("data", [])
        
        # Should have transition to Completed
        assert any(
            h.get("new_status") == "Completed" 
            for h in history
        ), "Should have transition to Completed in history"
        
        # Verify dashboard stats updated
        dashboard_response = requests.get(f"{base_url}/api/dashboard/stats", headers=api_headers)
        stats = dashboard_response.json().get("data", {})
        assert stats.get("final_completed") >= 1, "Should show at least 1 completed final measure"











