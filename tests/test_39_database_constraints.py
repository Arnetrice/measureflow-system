"""
Test 39: Database Constraint Violations

This test verifies that database constraints properly prevent invalid data:
1. Invalid ENUM values
2. NULL in required fields
3. Foreign key violations
4. Service layer validation
"""

import sys
import os
from sqlalchemy import text

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from core.database.db import DatabaseManager
from core.services.status_management_service import StatusManagementService


def print_test_header(test_num, title):
    """Print a formatted test header"""
    print(f"\n{'='*70}")
    print(f"Test {test_num}: {title}")
    print(f"{'='*70}")


def print_result(passed, message):
    """Print test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {message}")


def test_1_invalid_status_type():
    """Test 1: Invalid Status Type in History (ENUM constraint)"""
    print_test_header(1, "Invalid Status Type in History")

    db_manager = DatabaseManager()

    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Try to insert with invalid status_type
            query = text("""
                INSERT INTO measure_sheet_status_history
                (measure_sheet_id, status_type, new_status, changed_by)
                VALUES (:measure_id, :status_type, :new_status, :changed_by)
            """)

            try:
                connection.execute(query, {
                    "measure_id": 1071,
                    "status_type": "invalid_type",  # Invalid ENUM value
                    "new_status": "Test",
                    "changed_by": "Tester"
                })
                session.commit()

                # If we get here, the insert succeeded (BAD)
                print_result(False, "Insert succeeded but should have failed!")
                return False

            except Exception as e:
                error_msg = str(e).lower()

                # Check for expected error messages
                if ("data truncated" in error_msg or
                    "invalid enum" in error_msg or
                    "invalid value" in error_msg or
                    "check constraint" in error_msg):
                    print_result(True, f"Insert correctly rejected: {str(e)[:100]}")
                    return True
                else:
                    print_result(False, f"Unexpected error: {str(e)[:100]}")
                    return False

    except Exception as e:
        print_result(False, f"Test setup failed: {str(e)}")
        return False


def test_2_null_in_required_field():
    """Test 2: NULL in Required Field"""
    print_test_header(2, "NULL in Required Field")

    db_manager = DatabaseManager()

    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Try to insert with NULL in new_status (required field)
            query = text("""
                INSERT INTO measure_sheet_status_history
                (measure_sheet_id, status_type, new_status, changed_by)
                VALUES (:measure_id, :status_type, :new_status, :changed_by)
            """)

            try:
                connection.execute(query, {
                    "measure_id": 1071,
                    "status_type": "initial",
                    "new_status": None,  # NULL value
                    "changed_by": "Tester"
                })
                session.commit()

                # If we get here, the insert succeeded (BAD)
                print_result(False, "Insert with NULL succeeded but should have failed!")
                return False

            except Exception as e:
                error_msg = str(e).lower()

                # Check for expected error messages
                if ("cannot be null" in error_msg or
                    "not null" in error_msg or
                    "integrity constraint" in error_msg):
                    print_result(True, f"NULL correctly rejected: {str(e)[:100]}")
                    return True
                else:
                    print_result(False, f"Unexpected error: {str(e)[:100]}")
                    return False

    except Exception as e:
        print_result(False, f"Test setup failed: {str(e)}")
        return False


def test_3_foreign_key_violation():
    """Test 3: Foreign Key Violation"""
    print_test_header(3, "Foreign Key Violation")

    db_manager = DatabaseManager()

    try:
        with db_manager.get_session() as session:
            connection = session.connection()

            # Try to insert history for non-existent measure sheet
            query = text("""
                INSERT INTO measure_sheet_status_history
                (measure_sheet_id, status_type, new_status, changed_by)
                VALUES (:measure_id, :status_type, :new_status, :changed_by)
            """)

            try:
                connection.execute(query, {
                    "measure_id": 999999,  # Non-existent measure sheet
                    "status_type": "initial",
                    "new_status": "Draft",
                    "changed_by": "Tester"
                })
                session.commit()

                # If we get here, the insert succeeded (BAD)
                print_result(False, "Foreign key violation not prevented!")
                return False

            except Exception as e:
                error_msg = str(e).lower()

                # Check for expected error messages
                if ("foreign key constraint" in error_msg or
                    "cannot add or update" in error_msg or
                    "constraint fails" in error_msg):
                    print_result(True, f"Foreign key violation correctly prevented: {str(e)[:100]}")
                    return True
                else:
                    print_result(False, f"Unexpected error: {str(e)[:100]}")
                    return False

    except Exception as e:
        print_result(False, f"Test setup failed: {str(e)}")
        return False


def test_4_python_service_validation():
    """Test 4: Test via Python Service"""
    print_test_header(4, "Python Service Validation")

    try:
        status_service = StatusManagementService()

        # Try to update status for non-existent measure sheet
        success, message = status_service.update_final_status(
            measure_sheet_id=999999,  # Non-existent
            new_status='Completed',
            changed_by='Tester'
        )

        print(f"Success: {success}")
        print(f"Message: {message}")

        if not success:
            if "not found" in message.lower() or "does not exist" in message.lower():
                print_result(True, "Service correctly rejected non-existent measure sheet")
                return True
            else:
                print_result(True, f"Service rejected with message: {message}")
                return True
        else:
            print_result(False, "Service should have rejected non-existent measure sheet")
            return False

    except Exception as e:
        error_msg = str(e).lower()
        if "not found" in error_msg or "does not exist" in error_msg:
            print_result(True, f"Service correctly raised exception: {str(e)[:100]}")
            return True
        else:
            print_result(False, f"Unexpected error: {str(e)}")
            return False


def run_all_tests():
    """Run all database constraint tests"""
    print("\n" + "="*70)
    print("TEST 39: DATABASE CONSTRAINT VIOLATIONS")
    print("="*70)
    print("\nTesting database integrity and constraint enforcement...")

    results = []

    # Run all tests
    results.append(("Invalid Status Type (ENUM)", test_1_invalid_status_type()))
    results.append(("NULL in Required Field", test_2_null_in_required_field()))
    results.append(("Foreign Key Violation", test_3_foreign_key_violation()))
    results.append(("Python Service Validation", test_4_python_service_validation()))

    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\n{'='*70}")
    print(f"Total: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All Tests PASSED! Database constraints are working correctly.")
    else:
        print("⚠️  Some tests failed. Database constraints need attention.")
    print(f"{'='*70}\n")

    return passed == total


if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test execution failed: {str(e)}")
        sys.exit(1)
