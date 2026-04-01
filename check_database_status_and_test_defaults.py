#!/usr/bin/env python3
"""
Database Status Check and Default Application Test Script
Created: 2026-01-20
Purpose: Check what migrations are needed and test Phase 2 default applications
"""

import sys
import os
from sqlalchemy import text, inspect
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.database.db import db_manager

# ANSI color codes for pretty output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{BOLD}{BLUE}{'='*80}{RESET}")
    print(f"{BOLD}{BLUE}{text:^80}{RESET}")
    print(f"{BOLD}{BLUE}{'='*80}{RESET}\n")

def print_success(text):
    """Print success message"""
    print(f"{GREEN}[OK] {text}{RESET}")

def print_error(text):
    """Print error message"""
    print(f"{RED}[ERROR] {text}{RESET}")

def print_warning(text):
    """Print warning message"""
    print(f"{YELLOW}[WARNING] {text}{RESET}")

def print_info(text):
    """Print info message"""
    print(f"{BLUE}[INFO] {text}{RESET}")


class DatabaseStatusChecker:
    """Check database status and required migrations"""

    def __init__(self):
        self.missing_columns = []
        self.existing_columns = []
        self.all_required_fields = self.get_all_required_fields()

    def get_all_required_fields(self):
        """Get all 74 required default fields (37 pairs)"""
        return {
            # Windows (8 pairs = 16 fields)
            'window_same_material': 'TINYINT(1)',
            'default_window_same_material': 'VARCHAR(255)',
            'window_same_glass_rating': 'TINYINT(1)',
            'default_window_same_glass_rating': 'VARCHAR(255)',
            'window_same_glass_makeup': 'TINYINT(1)',
            'default_window_same_glass_makeup': 'VARCHAR(255)',
            'window_same_glass_color': 'TINYINT(1)',
            'default_window_same_glass_color': 'VARCHAR(255)',
            'window_same_privacy_glass': 'TINYINT(1)',
            'default_window_same_privacy_glass': 'VARCHAR(255)',
            'window_same_tempered_glass': 'TINYINT(1)',
            'default_window_same_tempered_glass': 'VARCHAR(255)',
            'window_same_frame_color': 'TINYINT(1)',
            'default_window_same_frame_color': 'VARCHAR(255)',
            'window_same_install_method': 'TINYINT(1)',
            'default_window_same_install_method': 'VARCHAR(255)',

            # SGD (9 pairs = 18 fields)
            'sgd_same_material': 'TINYINT(1)',
            'default_sgd_same_material': 'VARCHAR(255)',
            'sgd_same_glass_rating': 'TINYINT(1)',
            'default_sgd_same_glass_rating': 'VARCHAR(255)',
            'sgd_same_glass_makeup': 'TINYINT(1)',
            'default_sgd_same_glass_makeup': 'VARCHAR(255)',
            'sgd_same_glass_color': 'TINYINT(1)',
            'default_sgd_same_glass_color': 'VARCHAR(255)',
            'sgd_same_privacy_glass': 'TINYINT(1)',
            'default_sgd_same_privacy_glass': 'VARCHAR(255)',
            'sgd_same_tempered_glass': 'TINYINT(1)',
            'default_sgd_same_tempered_glass': 'VARCHAR(255)',
            'sgd_same_hardware_finish': 'TINYINT(1)',
            'default_sgd_same_hardware_finish': 'VARCHAR(255)',
            'sgd_same_frame_color': 'TINYINT(1)',
            'default_sgd_same_frame_color': 'VARCHAR(255)',
            'sgd_same_finish': 'TINYINT(1)',
            'default_sgd_same_finish': 'VARCHAR(255)',

            # Swing Door (10 pairs = 20 fields)
            'swing_door_same_material': 'TINYINT(1)',
            'default_swing_door_same_material': 'VARCHAR(255)',
            'swing_door_same_frame_color': 'TINYINT(1)',
            'default_swing_door_same_frame_color': 'VARCHAR(255)',
            'swing_door_same_glass_rating': 'TINYINT(1)',
            'default_swing_door_same_glass_rating': 'VARCHAR(255)',
            'swing_door_same_glass_makeup': 'TINYINT(1)',
            'default_swing_door_same_glass_makeup': 'VARCHAR(255)',
            'swing_door_same_glass_color': 'TINYINT(1)',
            'default_swing_door_same_glass_color': 'VARCHAR(255)',
            'swing_door_same_privacy_glass': 'TINYINT(1)',
            'default_swing_door_same_privacy_glass': 'VARCHAR(255)',
            'swing_door_same_tempered_glass': 'TINYINT(1)',
            'default_swing_door_same_tempered_glass': 'VARCHAR(255)',
            'swing_door_same_hardware_finish': 'TINYINT(1)',
            'default_swing_door_same_hardware_finish': 'VARCHAR(255)',
            'swing_door_same_bore_prep': 'TINYINT(1)',
            'default_swing_door_same_bore_prep': 'VARCHAR(255)',
            'swing_door_same_prefinish': 'TINYINT(1)',
            'default_swing_door_same_prefinish': 'VARCHAR(255)',

            # Specialty Door (10 pairs = 20 fields)
            'spec_door_same_material': 'TINYINT(1)',
            'default_spec_door_same_material': 'VARCHAR(255)',
            'spec_door_same_frame_color': 'TINYINT(1)',
            'default_spec_door_same_frame_color': 'VARCHAR(255)',
            'spec_door_same_glass_rating': 'TINYINT(1)',
            'default_spec_door_same_glass_rating': 'VARCHAR(255)',
            'spec_door_same_glass_makeup': 'TINYINT(1)',
            'default_spec_door_same_glass_makeup': 'VARCHAR(255)',
            'spec_door_same_glass_color': 'TINYINT(1)',
            'default_spec_door_same_glass_color': 'VARCHAR(255)',
            'spec_door_same_privacy_glass': 'TINYINT(1)',
            'default_spec_door_same_privacy_glass': 'VARCHAR(255)',
            'spec_door_same_tempered_glass': 'TINYINT(1)',
            'default_spec_door_same_tempered_glass': 'VARCHAR(255)',
            'spec_door_same_hardware_finish': 'TINYINT(1)',
            'default_spec_door_same_hardware_finish': 'VARCHAR(255)',
            'spec_door_same_bore_prep': 'TINYINT(1)',
            'default_spec_door_same_bore_prep': 'VARCHAR(255)',
            'spec_door_same_prefinish': 'TINYINT(1)',
            'default_spec_door_same_prefinish': 'VARCHAR(255)',
        }

    def check_measure_sheets_columns(self):
        """Check which columns exist in measure_sheets table"""
        print_header("Checking measure_sheets Table Schema")

        try:
            with db_manager.get_session() as session:
                inspector = inspect(session.connection())
                columns = inspector.get_columns('measure_sheets')
                column_names = [col['name'] for col in columns]

                print_info(f"Total columns in measure_sheets: {len(column_names)}")

                # Check each required field
                for field_name, field_type in self.all_required_fields.items():
                    if field_name in column_names:
                        self.existing_columns.append(field_name)
                    else:
                        self.missing_columns.append(field_name)

                # Print summary
                print(f"\n{BOLD}Field Status:{RESET}")
                print_success(f"Existing fields: {len(self.existing_columns)}/74")

                if self.missing_columns:
                    print_error(f"Missing fields: {len(self.missing_columns)}/74")
                    print(f"\n{BOLD}Missing Fields:{RESET}")
                    for field in self.missing_columns:
                        print(f"  {RED}• {field} ({self.all_required_fields[field]}){RESET}")
                else:
                    print_success("All 74 required fields are present!")

                return len(self.missing_columns) == 0

        except Exception as e:
            print_error(f"Error checking schema: {e}")
            return False

    def check_migrations_needed(self):
        """Determine which migrations need to be run"""
        print_header("Migration Status Check")

        if not self.missing_columns:
            print_success("No migrations needed - all fields present!")
            return []

        needed_migrations = []

        # Check for add_all_missing_default_fields.sql fields
        migration_1_fields = [
            'window_same_glass_makeup', 'default_window_same_glass_makeup',
            'window_same_glass_color', 'default_window_same_glass_color',
            'window_same_privacy_glass', 'default_window_same_privacy_glass',
            'sgd_same_glass_makeup', 'default_sgd_same_glass_makeup',
            'sgd_same_glass_color', 'default_sgd_same_glass_color',
            'sgd_same_privacy_glass', 'default_sgd_same_privacy_glass',
            'sgd_same_finish', 'default_sgd_same_finish'
        ]

        if any(field in self.missing_columns for field in migration_1_fields):
            needed_migrations.append('add_all_missing_default_fields.sql')

        # Check for add_spec_door_tempered_glass_fields.sql fields
        migration_2_fields = [
            'spec_door_same_tempered_glass',
            'default_spec_door_same_tempered_glass'
        ]

        if any(field in self.missing_columns for field in migration_2_fields):
            needed_migrations.append('add_spec_door_tempered_glass_fields.sql')

        if needed_migrations:
            print_warning("The following migrations need to be run:")
            for migration in needed_migrations:
                print(f"  {YELLOW}• migrations/{migration}{RESET}")
            print(f"\n{BOLD}To apply migrations:{RESET}")
            print(f"  mysql -u <user> -p <database> < migrations/{needed_migrations[0]}")

        return needed_migrations


class DefaultApplicationTester:
    """Test that Phase 2 default applications work correctly"""

    def __init__(self):
        self.test_results = []

    def create_test_measure_sheet(self, product_type):
        """Create a test measure sheet with defaults set"""
        print_info(f"Creating test measure sheet for {product_type}...")

        try:
            from src.core.database.measure_sheet_db import MeasureSheetDatabase
            db = MeasureSheetDatabase()

            # Create test payload with all defaults enabled
            payload = {
                'customer_id': 1,  # Assuming customer 1 exists
                'project_name': f'TEST_{product_type}_Defaults_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
                'measure_type': 'Initial',
                'line_items': [
                    {
                        'product_type': product_type,
                        'room': 'Test Room',
                        'width_initial': 36.0,
                        'height_initial': 60.0,
                        'quantity': 1
                    }
                ]
            }

            # Add product-specific defaults
            if product_type == 'Windows':
                payload.update({
                    'window_same_material': True,
                    'default_window_same_material': 'Vinyl',
                    'window_same_glass_rating': True,
                    'default_window_same_glass_rating': 'Double Pane',
                    'window_same_glass_makeup': True,
                    'default_window_same_glass_makeup': 'Insulated',
                    'window_same_glass_color': True,
                    'default_window_same_glass_color': 'Clear',
                    'window_same_privacy_glass': True,
                    'default_window_same_privacy_glass': 'No',
                    'window_same_tempered_glass': True,
                    'default_window_same_tempered_glass': 'Yes',
                    'window_same_frame_color': True,
                    'default_window_same_frame_color': 'White',
                    'window_same_install_method': True,
                    'default_window_same_install_method': 'Fin Flange'
                })
            elif product_type == 'Sliding Glass Door':
                payload.update({
                    'sgd_same_material': True,
                    'default_sgd_same_material': 'Aluminum',
                    'sgd_same_glass_rating': True,
                    'default_sgd_same_glass_rating': 'Tempered',
                    'sgd_same_glass_makeup': True,
                    'default_sgd_same_glass_makeup': 'Single Pane',
                    'sgd_same_glass_color': True,
                    'default_sgd_same_glass_color': 'Bronze',
                    'sgd_same_privacy_glass': True,
                    'default_sgd_same_privacy_glass': 'Yes',
                    'sgd_same_tempered_glass': True,
                    'default_sgd_same_tempered_glass': 'Yes',
                    'sgd_same_hardware_finish': True,
                    'default_sgd_same_hardware_finish': 'Brushed Nickel',
                    'sgd_same_frame_color': True,
                    'default_sgd_same_frame_color': 'Bronze',
                    'sgd_same_finish': True,
                    'default_sgd_same_finish': 'Smooth'
                })
            elif product_type == 'Swing Door':
                payload.update({
                    'swing_door_same_material': True,
                    'default_swing_door_same_material': 'Fiberglass',
                    'swing_door_same_frame_color': True,
                    'default_swing_door_same_frame_color': 'White',
                    'swing_door_same_glass_rating': True,
                    'default_swing_door_same_glass_rating': 'Tempered',
                    'swing_door_same_glass_makeup': True,
                    'default_swing_door_same_glass_makeup': 'Double Pane',
                    'swing_door_same_glass_color': True,
                    'default_swing_door_same_glass_color': 'Clear',
                    'swing_door_same_privacy_glass': True,
                    'default_swing_door_same_privacy_glass': 'No',
                    'swing_door_same_tempered_glass': True,
                    'default_swing_door_same_tempered_glass': 'Yes',
                    'swing_door_same_hardware_finish': True,
                    'default_swing_door_same_hardware_finish': 'Satin Nickel',
                    'swing_door_same_bore_prep': True,
                    'default_swing_door_same_bore_prep': 'Standard',
                    'swing_door_same_prefinish': True,
                    'default_swing_door_same_prefinish': 'White'
                })
            elif product_type == 'Specialty Door':
                payload.update({
                    'spec_door_same_material': True,
                    'default_spec_door_same_material': 'Steel',
                    'spec_door_same_frame_color': True,
                    'default_spec_door_same_frame_color': 'Black',
                    'spec_door_same_glass_rating': True,
                    'default_spec_door_same_glass_rating': 'Safety Glass',
                    'spec_door_same_glass_makeup': True,
                    'default_spec_door_same_glass_makeup': 'Laminated',
                    'spec_door_same_glass_color': True,
                    'default_spec_door_same_glass_color': 'Tinted',
                    'spec_door_same_privacy_glass': True,
                    'default_spec_door_same_privacy_glass': 'Yes',
                    'spec_door_same_tempered_glass': True,
                    'default_spec_door_same_tempered_glass': 'Yes',
                    'spec_door_same_hardware_finish': True,
                    'default_spec_door_same_hardware_finish': 'Oil Rubbed Bronze',
                    'spec_door_same_bore_prep': True,
                    'default_spec_door_same_bore_prep': 'Mortise',
                    'spec_door_same_prefinish': True,
                    'default_spec_door_same_prefinish': 'Black'
                })

            # Create measure sheet
            measure_sheet_id = db.create_measure_sheet(payload)
            print_success(f"Created test measure sheet: {measure_sheet_id}")

            return measure_sheet_id

        except Exception as e:
            print_error(f"Failed to create test measure sheet: {e}")
            import traceback
            traceback.print_exc()
            return None

    def verify_defaults_applied(self, measure_sheet_id, product_type):
        """Verify that defaults were applied to line items"""
        print_info(f"Verifying defaults applied for {product_type}...")

        try:
            with db_manager.get_session() as session:
                # Query line items
                result = session.execute(text("""
                    SELECT
                        material_type, glass_rating, glass_make_up, glass_color,
                        privacy_glass, tempered_glass, frame_color, hardware_finish,
                        door_finish, bore_prep, fin_flange
                    FROM measure_lines
                    WHERE measure_sheet_id = :measure_sheet_id
                    AND measure_type = 'Initial'
                """), {'measure_sheet_id': measure_sheet_id})

                line = result.fetchone()

                if not line:
                    print_error("No line items found!")
                    return False

                # Check expected values based on product type
                expected_values = {}
                if product_type == 'Windows':
                    expected_values = {
                        'material_type': 'Vinyl',
                        'glass_rating': 'Double Pane',
                        'glass_make_up': 'Insulated',
                        'glass_color': 'Clear',
                        'privacy_glass': 'No',
                        'tempered_glass': 'Yes',
                        'frame_color': 'White',
                        'fin_flange': 'Fin Flange'
                    }
                elif product_type == 'Sliding Glass Door':
                    expected_values = {
                        'material_type': 'Aluminum',
                        'glass_rating': 'Tempered',
                        'glass_make_up': 'Single Pane',
                        'glass_color': 'Bronze',
                        'privacy_glass': 'Yes',
                        'tempered_glass': 'Yes',
                        'hardware_finish': 'Brushed Nickel',
                        'frame_color': 'Bronze',
                        'door_finish': 'Smooth'
                    }
                elif product_type == 'Swing Door':
                    expected_values = {
                        'material_type': 'Fiberglass',
                        'frame_color': 'White',
                        'glass_rating': 'Tempered',
                        'glass_make_up': 'Double Pane',
                        'glass_color': 'Clear',
                        'privacy_glass': 'No',
                        'tempered_glass': 'Yes',
                        'hardware_finish': 'Satin Nickel',
                        'bore_prep': 'Standard',
                        'door_finish': 'White'
                    }
                elif product_type == 'Specialty Door':
                    expected_values = {
                        'material_type': 'Steel',
                        'frame_color': 'Black',
                        'glass_rating': 'Safety Glass',
                        'glass_make_up': 'Laminated',
                        'glass_color': 'Tinted',
                        'privacy_glass': 'Yes',
                        'tempered_glass': 'Yes',
                        'hardware_finish': 'Oil Rubbed Bronze',
                        'bore_prep': 'Mortise',
                        'door_finish': 'Black'
                    }

                # Verify each field
                all_passed = True
                field_mapping = {
                    'material_type': 0,
                    'glass_rating': 1,
                    'glass_make_up': 2,
                    'glass_color': 3,
                    'privacy_glass': 4,
                    'tempered_glass': 5,
                    'frame_color': 6,
                    'hardware_finish': 7,
                    'door_finish': 8,
                    'bore_prep': 9,
                    'fin_flange': 10
                }

                print(f"\n{BOLD}Field Verification:{RESET}")
                for field, expected_value in expected_values.items():
                    actual_value = line[field_mapping[field]]
                    if actual_value == expected_value:
                        print_success(f"{field}: '{actual_value}' ✓")
                    else:
                        print_error(f"{field}: Expected '{expected_value}', got '{actual_value}' ✗")
                        all_passed = False

                return all_passed

        except Exception as e:
            print_error(f"Error verifying defaults: {e}")
            import traceback
            traceback.print_exc()
            return False

    def run_tests(self):
        """Run all default application tests"""
        print_header("Phase 2 Default Application Tests")

        product_types = ['Windows', 'Sliding Glass Door', 'Swing Door', 'Specialty Door']

        results = {}
        for product_type in product_types:
            print(f"\n{BOLD}Testing {product_type}:{RESET}")
            print("-" * 80)

            measure_sheet_id = self.create_test_measure_sheet(product_type)
            if measure_sheet_id:
                passed = self.verify_defaults_applied(measure_sheet_id, product_type)
                results[product_type] = passed
            else:
                results[product_type] = False

        # Print summary
        print_header("Test Summary")
        all_passed = all(results.values())

        for product_type, passed in results.items():
            if passed:
                print_success(f"{product_type}: PASSED")
            else:
                print_error(f"{product_type}: FAILED")

        if all_passed:
            print(f"\n{GREEN}{BOLD}*** All tests PASSED! Phase 2 is working correctly! ***{RESET}")
        else:
            print(f"\n{RED}{BOLD}*** Some tests FAILED. Please review the errors above. ***{RESET}")

        return all_passed


def main():
    """Main execution"""
    print(f"\n{BOLD}{BLUE}STH ERP V2 - Database Status & Default Application Test{RESET}")
    print(f"{BLUE}Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}")

    # Step 1: Check database schema
    checker = DatabaseStatusChecker()
    schema_ok = checker.check_measure_sheets_columns()

    # Step 2: Check migrations needed
    needed_migrations = checker.check_migrations_needed()

    if needed_migrations:
        print(f"\n{YELLOW}{BOLD}*** WARNING: Database migrations are needed! ***{RESET}")
        print(f"{YELLOW}Please run the migrations before testing defaults.{RESET}")
        response = input(f"\n{BOLD}Continue with tests anyway? (y/n): {RESET}").strip().lower()
        if response != 'y':
            print(f"\n{BLUE}Exiting. Please run migrations first.{RESET}")
            return 1

    # Step 3: Run default application tests
    print(f"\n{BOLD}Proceeding with Phase 2 default application tests...{RESET}")
    response = input(f"This will create test measure sheets. Continue? (y/n): ").strip().lower()

    if response == 'y':
        tester = DefaultApplicationTester()
        success = tester.run_tests()
        return 0 if success else 1
    else:
        print(f"\n{BLUE}Tests cancelled by user.{RESET}")
        return 0


if __name__ == '__main__':
    sys.exit(main())
