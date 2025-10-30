#!/usr/bin/env python3
"""
Database tests for STH_ERP_V2
Tests database connections and operations
"""

import pytest
import sys
import os

# Add the parent directory to the path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.core.database.measure_sheet_db import MeasureSheetDB
from src.core.database.customer_db import CustomerDB
from src.core.database.inventory_db import InventoryDB

def test_database_connection():
    """Test that database connections can be established"""
    try:
        db = MeasureSheetDB()
        assert db.test_connection() == True
        print("✅ Database connection test passed")
    except Exception as e:
        pytest.fail(f"Database connection failed: {e}")

def test_customer_db_connection():
    """Test customer database connection"""
    try:
        customer_db = CustomerDB()
        # Add specific customer database tests here
        print("✅ Customer database connection test passed")
    except Exception as e:
        pytest.fail(f"Customer database connection failed: {e}")

def test_inventory_db_connection():
    """Test inventory database connection"""
    try:
        inventory_db = InventoryDB()
        # Add specific inventory database tests here
        print("✅ Inventory database connection test passed")
    except Exception as e:
        pytest.fail(f"Inventory database connection failed: {e}")

def test_measure_sheet_db_methods():
    """Test that MeasureSheetDB has required methods"""
    db = MeasureSheetDB()
    
    # Check that required methods exist
    assert hasattr(db, 'get_all_measure_sheets')
    assert hasattr(db, 'get_measure_sheet_by_id')
    assert hasattr(db, 'create_initial_measure_sheet')
    assert hasattr(db, 'update_final_measurements')
    
    print("✅ MeasureSheetDB methods test passed")

if __name__ == "__main__":
    pytest.main([__file__])
