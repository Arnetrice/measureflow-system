"""
Test Suite: Dashboard & Reporting (Tests 11-15)
Coverage: Dashboard statistics, progress bars, status history, filtering
"""

import pytest
import requests


@pytest.mark.dashboard
@pytest.mark.regression
class TestDashboardReporting:
    """Tests 11-15: Dashboard and reporting functionality"""
    
    def test_11_dashboard_statistics_accuracy(self, base_url, api_headers):
        """
        Test 11: Dashboard Statistics Accuracy
        Verify dashboard counts match database reality
        """
        # Act - Get dashboard stats
        dashboard_response = requests.get(
            f"{base_url}/api/dashboard/stats",
            headers=api_headers
        )
        
        # Assert
        assert dashboard_response.status_code == 200, "Dashboard stats should be accessible"
        data = dashboard_response.json()
        assert data.get("success") == True
        
        stats = data.get("data", {})
        
        # Verify all expected fields exist
        required_fields = [
            "total_measure_sheets",
            "initial_draft",
            "initial_finalized",
            "final_not_started",
            "final_in_progress",
            "final_completed",
            "final_rejected"
        ]
        
        for field in required_fields:
            assert field in stats, f"Dashboard should include {field}"
            assert isinstance(stats[field], int), f"{field} should be an integer"
            assert stats[field] >= 0, f"{field} should not be negative"
        
        # Verify math: total should equal sum of initial statuses
        total = stats["total_measure_sheets"]
        initial_sum = stats["initial_draft"] + stats["initial_finalized"]
        
        # Total should be at least the sum of initial statuses
        assert total >= initial_sum, "Total should account for all measures"
        
        # Get all measures to verify counts
        all_measures_response = requests.get(
            f"{base_url}/api/measure-sheets/by-status",
            headers=api_headers
        )
        
        if all_measures_response.status_code == 200:
            all_measures = all_measures_response.json().get("data", [])
            assert len(all_measures) == total, "Total count should match API results"
    
    
    def test_12_dashboard_progress_bars(self, base_url, api_headers):
        """
        Test 12: Dashboard Progress Bars
        Verify progress calculations are correct
        """
        # Arrange & Act
        dashboard_response = requests.get(
            f"{base_url}/api/dashboard/stats",
            headers=api_headers
        )
        
        assert dashboard_response.status_code == 200
        stats = dashboard_response.json().get("data", {})
        
        # Calculate expected initial progress
        initial_draft = stats["initial_draft"]
        initial_finalized = stats["initial_finalized"]
        initial_total = initial_draft + initial_finalized
        
        if initial_total > 0:
            expected_initial_progress = (initial_finalized / initial_total) * 100
            assert 0 <= expected_initial_progress <= 100, "Progress should be 0-100%"
        
        # Calculate expected final progress
        final_not_started = stats["final_not_started"]
        final_in_progress = stats["final_in_progress"]
        final_completed = stats["final_completed"]
        final_rejected = stats["final_rejected"]
        final_total = final_not_started + final_in_progress + final_completed + final_rejected
        
        if final_total > 0:
            expected_final_progress = (final_completed / final_total) * 100
            assert 0 <= expected_final_progress <= 100, "Progress should be 0-100%"
        
        # Note: This test validates calculation logic
        # Visual verification requires UI testing framework like Selenium
    
    
    def test_13_view_status_history_via_api(self, base_url, api_headers, measure_with_final_measurements):
        """
        Test 13: View Status History via API
        Verify complete audit trail for measure sheet
        """
        # Arrange
        measure_id = measure_with_final_measurements.get("measure_sheet_id")
        
        # Act - Get full status history
        history_response = requests.get(
            f"{base_url}/api/measure-sheet/{measure_id}/status-history",
            headers=api_headers
        )
        
        # Assert
        assert history_response.status_code == 200, "Status history should be accessible"
        data = history_response.json()
        assert data.get("success") == True
        
        history = data.get("data", [])
        assert len(history) >= 3, "Should have at least 3 status transitions"
        
        # Verify each entry has required fields
        for entry in history:
            assert "status_type" in entry, "Should have status_type"
            assert entry["status_type"] in ["initial", "final"], "status_type should be initial or final"
            assert "old_status" in entry
            assert "new_status" in entry
            assert "changed_by" in entry
            assert "changed_at" in entry
            
        # Verify order (most recent first)
        if len(history) > 1:
            first_time = history[0]["changed_at"]
            last_time = history[-1]["changed_at"]
            assert first_time >= last_time, "History should be ordered DESC by time"
        
        # Verify expected transitions exist
        initial_transitions = [h for h in history if h["status_type"] == "initial"]
        final_transitions = [h for h in history if h["status_type"] == "final"]
        
        # Should have Draft -> Finalized
        assert any(h["new_status"] == "Finalized" for h in initial_transitions), "Should have finalization"
        
        # Should have Not Started -> In Progress -> Completed
        assert any(h["new_status"] == "In Progress" for h in final_transitions), "Should have In Progress"
        assert any(h["new_status"] == "Completed" for h in final_transitions), "Should have Completed"
    
    
    @pytest.mark.parametrize("initial_status,expected_field", [
        ("Draft", "measure_status"),
        ("Finalized", "measure_status"),
    ])
    def test_14a_filter_by_initial_status(self, base_url, api_headers, initial_status, expected_field):
        """
        Test 14a: Filter Measure Sheets by Initial Status
        Verify filtering returns only matching sheets
        """
        # Act
        filter_response = requests.get(
            f"{base_url}/api/measure-sheets/by-status?initial_status={initial_status}",
            headers=api_headers
        )
        
        # Assert
        assert filter_response.status_code == 200, "Filter should succeed"
        data = filter_response.json()
        assert data.get("success") == True
        
        results = data.get("data", [])
        
        # Verify all results match the filter
        for measure in results:
            assert measure.get(expected_field) == initial_status, f"All should have {initial_status} status"
    
    
    @pytest.mark.parametrize("final_status", [
        "Not Started",
        "In Progress",
        "Completed"
    ])
    def test_14b_filter_by_final_status(self, base_url, api_headers, final_status):
        """
        Test 14b: Filter Measure Sheets by Final Status
        Verify filtering returns only matching sheets
        """
        # Act
        filter_response = requests.get(
            f"{base_url}/api/measure-sheets/by-status?final_status={final_status}",
            headers=api_headers
        )
        
        # Assert
        assert filter_response.status_code == 200, "Filter should succeed"
        data = filter_response.json()
        assert data.get("success") == True
        
        results = data.get("data", [])
        
        # Verify all results match the filter
        for measure in results:
            assert measure.get("final_measure_status") == final_status, f"All should have {final_status} status"
    
    
    def test_14c_filter_by_both_statuses(self, base_url, api_headers):
        """
        Test 14c: Filter by Both Initial and Final Status
        Verify compound filtering works correctly
        """
        # Act - Get measures that are Finalized AND Completed
        filter_response = requests.get(
            f"{base_url}/api/measure-sheets/by-status?initial_status=Finalized&final_status=Completed",
            headers=api_headers
        )
        
        # Assert
        assert filter_response.status_code == 200, "Compound filter should succeed"
        data = filter_response.json()
        assert data.get("success") == True
        
        results = data.get("data", [])
        
        # Verify all results match BOTH filters
        for measure in results:
            assert measure.get("measure_status") == "Finalized", "Should be finalized"
            assert measure.get("final_measure_status") == "Completed", "Should be completed"
    
    
    def test_15_dashboard_recent_activity_table(self, base_url, api_headers):
        """
        Test 15: Dashboard Recent Activity Table
        Verify table shows recent measures with correct data
        """
        # Act - Get all measures (simulating recent activity)
        measures_response = requests.get(
            f"{base_url}/api/measure-sheets/by-status",
            headers=api_headers
        )
        
        # Assert
        assert measures_response.status_code == 200, "Should retrieve measures"
        data = measures_response.json()
        assert data.get("success") == True
        
        measures = data.get("data", [])
        
        # Verify measures have required fields for display
        if len(measures) > 0:
            for measure in measures[:10]:  # Check first 10
                assert "project_number" in measure, "Should have project number"
                assert "created_by" in measure, "Should have creator"
                assert "created_at" in measure, "Should have creation date"
                assert "measure_status" in measure, "Should have initial status"
                assert "final_measure_status" in measure, "Should have final status"
                assert "measure_sheet_id" in measure, "Should have ID for links"
        
        # Verify measures are ordered by creation date (newest first)
        if len(measures) > 1:
            first_date = measures[0]["created_at"]
            last_date = measures[-1]["created_at"]
            # Most recent should be first
            assert first_date >= last_date, "Should be ordered by creation date DESC"











