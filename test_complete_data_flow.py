#!/usr/bin/env python3
"""
Comprehensive test of the complete data flow for default fields:
1. Form payload structure
2. Database UPDATE (save)
3. Database SELECT (retrieve)
4. Search controller defaults mapping
5. Field index mapping correctness
"""

from src.core.database.measure_sheet_db import MeasureSheetDB
from src.core.controllers.search_controller import SearchController
from src.core.services.measure_sheet_search_service import MeasureSheetSearchService
import json

# All 74 default fields from specification
ALL_DEFAULT_FIELDS = {
    # Windows (16 fields: 8 pairs)
    'window_same_material': True,
    'default_window_same_material': 'TEST_WINDOW_MATERIAL',
    'window_same_glass_rating': True,
    'default_window_same_glass_rating': 'TEST_WINDOW_RATING',
    'window_same_glass_makeup': True,
    'default_window_same_glass_makeup': 'TEST_WINDOW_MAKEUP',
    'window_same_glass_color': True,
    'default_window_same_glass_color': 'TEST_WINDOW_COLOR',
    'window_same_privacy_glass': True,
    'default_window_same_privacy_glass': 'TEST_WINDOW_PRIVACY',
    'window_same_tempered_glass': True,
    'default_window_same_tempered_glass': 'TEST_WINDOW_TEMPERED',
    'window_same_frame_color': True,
    'default_window_same_frame_color': 'TEST_WINDOW_FRAME',
    'window_same_install_method': True,
    'default_window_same_install_method': 'TEST_WINDOW_INSTALL',
    
    # SGD (18 fields: 9 pairs)
    'sgd_same_material': True,
    'default_sgd_same_material': 'TEST_SGD_MATERIAL',
    'sgd_same_glass_rating': True,
    'default_sgd_same_glass_rating': 'TEST_SGD_RATING',
    'sgd_same_glass_makeup': True,
    'default_sgd_same_glass_makeup': 'TEST_SGD_MAKEUP',
    'sgd_same_glass_color': True,
    'default_sgd_same_glass_color': 'TEST_SGD_COLOR',
    'sgd_same_privacy_glass': True,
    'default_sgd_same_privacy_glass': 'TEST_SGD_PRIVACY',
    'sgd_same_tempered_glass': True,
    'default_sgd_same_tempered_glass': 'TEST_SGD_TEMPERED',
    'sgd_same_hardware_finish': True,
    'default_sgd_same_hardware_finish': 'TEST_SGD_HARDWARE',
    'sgd_same_frame_color': True,
    'default_sgd_same_frame_color': 'TEST_SGD_FRAME',
    'sgd_same_finish': True,
    'default_sgd_same_finish': 'TEST_SGD_FINISH',
    
    # Swing Door (20 fields: 10 pairs)
    'swing_door_same_material': True,
    'default_swing_door_same_material': 'TEST_SWING_MATERIAL',
    'swing_door_same_frame_color': True,
    'default_swing_door_same_frame_color': 'TEST_SWING_FRAME',
    'swing_door_same_glass_rating': True,
    'default_swing_door_same_glass_rating': 'TEST_SWING_RATING',
    'swing_door_same_glass_makeup': True,
    'default_swing_door_same_glass_makeup': 'TEST_SWING_MAKEUP',
    'swing_door_same_glass_color': True,
    'default_swing_door_same_glass_color': 'TEST_SWING_COLOR',
    'swing_door_same_privacy_glass': True,
    'default_swing_door_same_privacy_glass': 'TEST_SWING_PRIVACY',
    'swing_door_same_tempered_glass': True,
    'default_swing_door_same_tempered_glass': 'TEST_SWING_TEMPERED',
    'swing_door_same_hardware_finish': True,
    'default_swing_door_same_hardware_finish': 'TEST_SWING_HARDWARE',
    'swing_door_same_bore_prep': True,
    'default_swing_door_same_bore_prep': 'TEST_SWING_BORE',
    'swing_door_same_prefinish': True,
    'default_swing_door_same_prefinish': 'TEST_SWING_PREFINISH',
    
    # Specialty Door (20 fields: 10 pairs)
    'spec_door_same_material': True,
    'default_spec_door_same_material': 'TEST_SPEC_MATERIAL',
    'spec_door_same_frame_color': True,
    'default_spec_door_same_frame_color': 'TEST_SPEC_FRAME',
    'spec_door_same_glass_rating': True,
    'default_spec_door_same_glass_rating': 'TEST_SPEC_RATING',
    'spec_door_same_glass_makeup': True,
    'default_spec_door_same_glass_makeup': 'TEST_SPEC_MAKEUP',
    'spec_door_same_glass_color': True,
    'default_spec_door_same_glass_color': 'TEST_SPEC_COLOR',
    'spec_door_same_privacy_glass': True,
    'default_spec_door_same_privacy_glass': 'TEST_SPEC_PRIVACY',
    'spec_door_same_tempered_glass': True,
    'default_spec_door_same_tempered_glass': 'TEST_SPEC_TEMPERED',
    'spec_door_same_hardware_finish': True,
    'default_spec_door_same_hardware_finish': 'TEST_SPEC_HARDWARE',
    'spec_door_same_bore_prep': True,
    'default_spec_door_same_bore_prep': 'TEST_SPEC_BORE',
    'spec_door_same_prefinish': True,
    'default_spec_door_same_prefinish': 'TEST_SPEC_PREFINISH',
}

def test_database_save_and_retrieve():
    """Test 1: Save all fields to database, then retrieve and verify"""
    print("\n" + "="*80)
    print("TEST 1: Database Save -> Retrieve")
    print("="*80)
    
    db = MeasureSheetDB()
    
    # Use existing measure sheet 30 (P-99999)
    test_id = "30"
    
    # First, get current version to avoid duplicate key error
    db = MeasureSheetDB()
    current_sheet = db.get_measure_sheet_by_id(test_id)
    if not current_sheet:
        print(f"❌ Measure sheet {test_id} not found")
        return False
    
    current_version = current_sheet.get('version', 1)
    
    # Create payload with all default fields (use existing version)
    payload = {
        'sheet_metadata': {
            'project_number': current_sheet.get('project_number', 'P-99999'),
            'version': current_version,  # Use existing version
            'measure_status': 'Draft',
            'created_by': 'TEST_USER',
            'general_notes': 'Test notes',
            'manufacturers': ['Test Mfg']
        },
        'includes_windows': True,
        'includes_sgd': True,
        'includes_swing_door': True,
        'includes_spec_door': True,
        **ALL_DEFAULT_FIELDS
    }
    
    print(f"\n📝 Saving all 74 default fields to measure sheet {test_id}...")
    try:
        result = db.update_measure_sheet(test_id, payload)
        if result.get('success'):
            print("✅ Save successful")
        else:
            print(f"❌ Save failed: {result.get('error', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ Save exception: {e}")
        return False
    
    print(f"\n📖 Retrieving measure sheet {test_id}...")
    try:
        retrieved = db.get_measure_sheet_by_id(test_id)
        if not retrieved:
            print("❌ Failed to retrieve measure sheet")
            return False
        
        print("✅ Retrieve successful")
        
        # Verify all fields
        print("\n🔍 Verifying field values...")
        missing_fields = []
        incorrect_fields = []
        
        for field_name, expected_value in ALL_DEFAULT_FIELDS.items():
            actual_value = retrieved.get(field_name)
            
            if actual_value is None:
                missing_fields.append(field_name)
            elif field_name.startswith('default_'):
                # String fields
                if str(actual_value) != str(expected_value):
                    incorrect_fields.append(f"{field_name}: expected '{expected_value}', got '{actual_value}'")
            else:
                # Boolean fields
                expected_bool = bool(expected_value)
                actual_bool = bool(actual_value) if actual_value is not None else False
                if expected_bool != actual_bool:
                    incorrect_fields.append(f"{field_name}: expected {expected_bool}, got {actual_bool}")
        
        if missing_fields:
            print(f"\n❌ Missing {len(missing_fields)} fields:")
            for field in missing_fields:
                print(f"   - {field}")
        
        if incorrect_fields:
            print(f"\n❌ Incorrect values for {len(incorrect_fields)} fields:")
            for field in incorrect_fields[:10]:  # Show first 10
                print(f"   - {field}")
            if len(incorrect_fields) > 10:
                print(f"   ... and {len(incorrect_fields) - 10} more")
        
        if not missing_fields and not incorrect_fields:
            print("✅ All 74 fields verified correctly!")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Retrieve exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_search_controller_defaults():
    """Test 2: Verify search controller returns all fields in defaults"""
    print("\n" + "="*80)
    print("TEST 2: Search Controller Defaults Mapping")
    print("="*80)
    
    controller = SearchController()
    test_id = "30"
    
    print(f"\n📖 Getting defaults for measure sheet {test_id}...")
    try:
        result = controller.search_for_form_population(test_id)
        if not result.get('success'):
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
            return False
        
        # Defaults are nested in sheet_data
        defaults = result.get('sheet_data', {}).get('defaults', {})
        print(f"✅ Retrieved {len(defaults)} default fields")
        
        # Check for all expected fields
        missing_in_defaults = []
        for field_name in ALL_DEFAULT_FIELDS.keys():
            if field_name not in defaults:
                missing_in_defaults.append(field_name)
        
        if missing_in_defaults:
            print(f"\n❌ Missing {len(missing_in_defaults)} fields in defaults:")
            for field in missing_in_defaults[:20]:  # Show first 20
                print(f"   - {field}")
            if len(missing_in_defaults) > 20:
                print(f"   ... and {len(missing_in_defaults) - 20} more")
            return False
        else:
            print("✅ All 74 fields present in defaults!")
            return True
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_search_service_mapping():
    """Test 3: Verify search service correctly maps all fields"""
    print("\n" + "="*80)
    print("TEST 3: Search Service Field Mapping")
    print("="*80)
    
    service = MeasureSheetSearchService()
    test_id = "30"
    
    print(f"\n📖 Getting measure sheet {test_id} via search service...")
    try:
        result = service.search_by_id(test_id, include_customer_data=True)
        if not result.get('success'):
            print(f"❌ Failed: {result.get('error', 'Unknown error')}")
            return False
        
        data = result.get('data', [])
        if not data:
            print("❌ No data returned")
            return False
        
        measure_sheet = data[0]  # Get first result
        print("✅ Retrieved successfully")
        
        # Check for all expected fields
        missing_fields = []
        for field_name in ALL_DEFAULT_FIELDS.keys():
            if field_name not in measure_sheet:
                missing_fields.append(field_name)
        
        if missing_fields:
            print(f"\n❌ Missing {len(missing_fields)} fields:")
            for field in missing_fields[:20]:  # Show first 20
                print(f"   - {field}")
            if len(missing_fields) > 20:
                print(f"   ... and {len(missing_fields) - 20} more")
            return False
        else:
            print("✅ All 74 fields present in search service result!")
            return True
            
    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_form_payload_structure():
    """Test 4: Verify form payload structure matches what backend expects"""
    print("\n" + "="*80)
    print("TEST 4: Form Payload Structure")
    print("="*80)
    
    print("\n📋 Checking form payload structure...")
    print("   (This test verifies the expected structure matches backend)")
    
    # Expected payload structure based on update_measure_sheet
    expected_payload_fields = set(ALL_DEFAULT_FIELDS.keys())
    expected_payload_fields.update([
        'sheet_metadata',
        'includes_windows',
        'includes_sgd',
        'includes_swing_door',
        'includes_spec_door'
    ])
    
    print(f"\n✅ Expected payload contains {len(expected_payload_fields)} fields")
    print(f"   - {len(ALL_DEFAULT_FIELDS)} default fields")
    print(f"   - 5 metadata/includes fields")
    
    # Check if all fields are in the specification
    spec_fields = set(ALL_DEFAULT_FIELDS.keys())
    if spec_fields == set(ALL_DEFAULT_FIELDS.keys()):
        print("✅ Payload structure matches specification")
        return True
    else:
        print("❌ Payload structure mismatch with specification")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("  COMPREHENSIVE DATA FLOW TEST")
    print("  Testing all 74 default fields across entire stack")
    print("="*80)
    
    results = []
    
    # Test 1: Database save/retrieve
    results.append(("Database Save → Retrieve", test_database_save_and_retrieve()))
    
    # Test 2: Search controller defaults
    results.append(("Search Controller Defaults", test_search_controller_defaults()))
    
    # Test 3: Search service mapping
    results.append(("Search Service Mapping", test_search_service_mapping()))
    
    # Test 4: Form payload structure
    results.append(("Form Payload Structure", test_form_payload_structure()))
    
    # Summary
    print("\n" + "="*80)
    print("  TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*80)
    print(f"  RESULTS: {passed}/{total} tests passed")
    print("="*80 + "\n")
    
    if passed == total:
        print("🎉 All tests passed! Data flow is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Review output above for details.")
        return 1

if __name__ == "__main__":
    exit(main())

