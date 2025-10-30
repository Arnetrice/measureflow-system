#!/usr/bin/env python3
"""
Test script to check customer data for measure sheet 1052
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.database.database_manager import DatabaseManager
from sqlalchemy import text

def test_measure_1052_customer():
    """Test customer data for measure sheet 1052"""
    
    db_manager = DatabaseManager()
    
    try:
        with db_manager.get_session() as session:
            connection = session.connection()
            
            # Check if measure sheet 1052 exists and has customer data
            query = text("""
            SELECT 
                ms.measure_sheet_id,
                ms.customer_id,
                c.first_name,
                c.last_name,
                c.email,
                c.primary_phone
            FROM measure_sheets ms
            LEFT JOIN customers c ON ms.customer_id = c.customer_id
            WHERE ms.measure_sheet_id = '1052'
            """)
            
            result = connection.execute(query).fetchone()
            
            if result:
                print("=== Measure Sheet 1052 Customer Data ===")
                print(f"Measure Sheet ID: {result[0]}")
                print(f"Customer ID: {result[1]}")
                print(f"First Name: {result[2]}")
                print(f"Last Name: {result[3]}")
                print(f"Email: {result[4]}")
                print(f"Phone: {result[5]}")
                
                if result[1] is None:
                    print("\n❌ ERROR: No customer_id found for measure sheet 1052!")
                elif result[2] is None:
                    print("\n❌ ERROR: Customer exists but has no first_name!")
                else:
                    print("\n✅ Customer data found!")
                    
            else:
                print("❌ Measure sheet 1052 not found!")
                
    except Exception as e:
        print(f"Error testing measure sheet 1052: {str(e)}")

if __name__ == "__main__":
    test_measure_1052_customer()
