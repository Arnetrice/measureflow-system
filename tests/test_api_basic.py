#!/usr/bin/env python3
"""
Basic API tests for STH_ERP_V2
Tests core API endpoints and responses
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from main import app

client = TestClient(app)

def test_home_page():
    """Test that the home page redirects properly"""
    response = client.get("/")
    assert response.status_code == 200
    assert "Redirecting to Initial Measure Interface" in response.text

def test_initial_measure_page():
    """Test that the initial measure page loads"""
    response = client.get("/measure-sheet/new")
    assert response.status_code == 200
    assert "STH Windows - Measure Sheet" in response.text

def test_whoami_endpoint():
    """Test the whoami endpoint for debugging"""
    response = client.get("/__whoami")
    assert response.status_code == 200
    data = response.json()
    assert "pid" in data
    assert "cwd" in data
    assert "python" in data

def test_measure_sheets_api():
    """Test the measure sheets API endpoint"""
    response = client.get("/api/measure-sheets")
    assert response.status_code == 200
    data = response.json()
    assert "success" in data

def test_database_stats_api():
    """Test the database stats API endpoint"""
    response = client.get("/api/database-stats")
    assert response.status_code == 200
    data = response.json()
    assert "success" in data

if __name__ == "__main__":
    pytest.main([__file__])
