#!/usr/bin/env python3
"""
Search Controller for STH_ERP_V2
Unified search controller for all search operations
"""

from typing import Dict, Optional
from ..services.measure_sheet_search_service import MeasureSheetSearchService
from ..database.change_order_db import ChangeOrderDB

class SearchController:
    """Unified search controller for all search operations"""
    
    def __init__(self):
        self.measure_search = MeasureSheetSearchService()
        self.change_orders = ChangeOrderDB()

    def _inject_change_order_badge(self, measure_sheet: Dict) -> Dict:
        """Add open change order count fields for UI badges."""
        try:
            ms_id = measure_sheet.get("measure_sheet_id")
            if ms_id is None:
                return measure_sheet

            open_co_count = self.change_orders.get_open_co_count(int(ms_id))
            measure_sheet["open_co_count"] = open_co_count
            measure_sheet["has_pending_co"] = open_co_count > 0
        except Exception:
            # Badge is non-critical; keep UI working even if CO count fails.
            pass
        return measure_sheet
    
    def search_measure_sheets(self, search_type: str, search_value: str, **kwargs) -> dict:
        """Unified measure sheet search"""
        try:
            if search_type == "id":
                include_customer_data = kwargs.get('include_customer_data', True)
                return self.measure_search.search_by_id(search_value, include_customer_data)
            
            elif search_type == "customer":
                limit = kwargs.get('limit', 50)
                return self.measure_search.search_by_customer(search_value, limit)
            
            elif search_type == "status":
                limit = kwargs.get('limit', 50)
                return self.measure_search.search_by_status(search_value, limit)
            
            elif search_type == "all":
                limit = kwargs.get('limit', 50)
                offset = kwargs.get('offset', 0)
                return self.measure_search.search_all(limit, offset)
            
            else:
                return {
                    "success": False, 
                    "error": "Invalid search type",
                    "message": f"Search type '{search_type}' is not supported. Use: 'id', 'customer', 'status', or 'all'"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Search operation failed"
            }
    
    def search_for_form_population(self, measure_id: str) -> dict:
        """Specialized search for form population with complete customer data and line items"""
        try:
            # Normalize measure ID to support M-, P-, or numeric formats
            # Convert M-11111 to P-11111 for database lookup
            if measure_id and str(measure_id).strip().upper().startswith('M-'):
                measure_id = 'P-' + str(measure_id).strip()[2:]

            # Try the measure_id as provided (now supports both measure_sheet_id and project_number)
            result = self.measure_search.search_by_id(measure_id, include_customer_data=True)
            
            if result["success"] and result["data"]:
                # Check if we have multiple results (multiple versions of same project)
                if len(result["data"]) > 1:
                    # Multiple versions found - return them for user selection
                    return {
                        "success": True,
                        "multiple_versions": True,
                        "versions": result["data"],
                        "message": f"Found {len(result['data'])} versions for this search. Please select a specific version."
                    }
                
                # Single result - proceed as before
                measure_sheet = result["data"][0]
                measure_sheet = self._inject_change_order_badge(measure_sheet)
                
                # Get initial line items only (for Initial Measure Sheet)
                line_items_result = self.measure_search.get_initial_line_items(measure_sheet["measure_sheet_id"])
                line_items = line_items_result.get("data", []) if line_items_result["success"] else []
                
                # Format for form population
                return {
                    "success": True,
                    "measure_sheet": measure_sheet,
                    "customer_data": {
                        "first_name": measure_sheet["customer_first_name"],
                        "last_name": measure_sheet["customer_last_name"],
                        "email": measure_sheet["customer_email"],
                        "phone": measure_sheet["customer_phone"]
                    },
                    "property_data": {
                        "address": measure_sheet.get("property_address", ""),
                        "city": measure_sheet.get("property_city", ""),
                        "state": measure_sheet.get("property_state", ""),
                        "zip": measure_sheet.get("property_zip", ""),
                        "nickname": measure_sheet.get("property_nickname", "")
                    },
                    "sheet_data": {
                        "measure_sheet_id": measure_sheet["measure_sheet_id"],
                        "branch": measure_sheet.get("branch", "Tampa"),
                        "project_number": measure_sheet.get("project_number", ""),
                        "version": measure_sheet.get("version", ""),
                        "measure_status": measure_sheet["measure_status"],
                        "created_at": measure_sheet["created_at"],
                        "created_by": measure_sheet["created_by"],
                        "general_notes": measure_sheet["general_notes"],
                        "manufacturers": measure_sheet["manufacturers"],
                        "lift_scaffold": measure_sheet.get("lift_scaffold", False),
                        "pool_screen": measure_sheet.get("pool_screen", False),
                        "roof_access": measure_sheet.get("roof_access", False),
                        "finance": measure_sheet.get("finance", False),
                        "defaults": {
                            "includes_windows": measure_sheet.get("includes_windows"),
                            "includes_sgd": measure_sheet.get("includes_sgd"),
                            "includes_swing_door": measure_sheet.get("includes_swing_door"),
                            "includes_spec_door": measure_sheet.get("includes_spec_door"),
                            "window_same_material": measure_sheet.get("window_same_material"),
                            "default_window_same_material": measure_sheet.get("default_window_same_material"),
                            "window_same_glass_rating": measure_sheet.get("window_same_glass_rating"),
                            "default_window_same_glass_rating": measure_sheet.get("default_window_same_glass_rating"),
                            "window_same_glass_makeup": measure_sheet.get("window_same_glass_makeup"),
                            "default_window_same_glass_makeup": measure_sheet.get("default_window_same_glass_makeup"),
                            "window_same_glass_color": measure_sheet.get("window_same_glass_color"),
                            "default_window_same_glass_color": measure_sheet.get("default_window_same_glass_color"),
                            "window_same_privacy_glass": measure_sheet.get("window_same_privacy_glass"),
                            "default_window_same_privacy_glass": measure_sheet.get("default_window_same_privacy_glass"),
                            "window_same_frame_color": measure_sheet.get("window_same_frame_color"),
                            "default_window_same_frame_color": measure_sheet.get("default_window_same_frame_color"),
                            "window_same_install_method": measure_sheet.get("window_same_install_method"),
                            "default_window_same_install_method": measure_sheet.get("default_window_same_install_method"),
                            "window_same_tempered_glass": measure_sheet.get("window_same_tempered_glass"),
                            "default_window_same_tempered_glass": measure_sheet.get("default_window_same_tempered_glass"),
                            "sgd_same_material": measure_sheet.get("sgd_same_material"),
                            "default_sgd_same_material": measure_sheet.get("default_sgd_same_material"),
                            "sgd_same_glass_rating": measure_sheet.get("sgd_same_glass_rating"),
                            "default_sgd_same_glass_rating": measure_sheet.get("default_sgd_same_glass_rating"),
                            "sgd_same_glass_makeup": measure_sheet.get("sgd_same_glass_makeup"),
                            "default_sgd_same_glass_makeup": measure_sheet.get("default_sgd_same_glass_makeup"),
                            "sgd_same_glass_color": measure_sheet.get("sgd_same_glass_color"),
                            "default_sgd_same_glass_color": measure_sheet.get("default_sgd_same_glass_color"),
                            "sgd_same_privacy_glass": measure_sheet.get("sgd_same_privacy_glass"),
                            "default_sgd_same_privacy_glass": measure_sheet.get("default_sgd_same_privacy_glass"),
                            "sgd_same_hardware_finish": measure_sheet.get("sgd_same_hardware_finish"),
                            "default_sgd_same_hardware_finish": measure_sheet.get("default_sgd_same_hardware_finish"),
                            "sgd_same_frame_color": measure_sheet.get("sgd_same_frame_color"),
                            "default_sgd_same_frame_color": measure_sheet.get("default_sgd_same_frame_color"),
                            "sgd_same_tempered_glass": measure_sheet.get("sgd_same_tempered_glass"),
                            "default_sgd_same_tempered_glass": measure_sheet.get("default_sgd_same_tempered_glass"),
                            "sgd_same_finish": measure_sheet.get("sgd_same_finish"),
                            "default_sgd_same_finish": measure_sheet.get("default_sgd_same_finish"),
                            # Swing Door defaults (all 10 fields)
                            "swing_door_same_material": measure_sheet.get("swing_door_same_material"),
                            "default_swing_door_same_material": measure_sheet.get("default_swing_door_same_material"),
                            "swing_door_same_frame_color": measure_sheet.get("swing_door_same_frame_color"),
                            "default_swing_door_same_frame_color": measure_sheet.get("default_swing_door_same_frame_color"),
                            "swing_door_same_glass_rating": measure_sheet.get("swing_door_same_glass_rating"),
                            "default_swing_door_same_glass_rating": measure_sheet.get("default_swing_door_same_glass_rating"),
                            "swing_door_same_glass_makeup": measure_sheet.get("swing_door_same_glass_makeup"),
                            "default_swing_door_same_glass_makeup": measure_sheet.get("default_swing_door_same_glass_makeup"),
                            "swing_door_same_glass_color": measure_sheet.get("swing_door_same_glass_color"),
                            "default_swing_door_same_glass_color": measure_sheet.get("default_swing_door_same_glass_color"),
                            "swing_door_same_privacy_glass": measure_sheet.get("swing_door_same_privacy_glass"),
                            "default_swing_door_same_privacy_glass": measure_sheet.get("default_swing_door_same_privacy_glass"),
                            "swing_door_same_hardware_finish": measure_sheet.get("swing_door_same_hardware_finish"),
                            "default_swing_door_same_hardware_finish": measure_sheet.get("default_swing_door_same_hardware_finish"),
                            "swing_door_same_bore_prep": measure_sheet.get("swing_door_same_bore_prep"),
                            "default_swing_door_same_bore_prep": measure_sheet.get("default_swing_door_same_bore_prep"),
                            "swing_door_same_prefinish": measure_sheet.get("swing_door_same_prefinish"),
                            "default_swing_door_same_prefinish": measure_sheet.get("default_swing_door_same_prefinish"),
                            "swing_door_same_tempered_glass": measure_sheet.get("swing_door_same_tempered_glass"),
                            "default_swing_door_same_tempered_glass": measure_sheet.get("default_swing_door_same_tempered_glass"),
                            # Specialty Door defaults (all 9 fields)
                            "spec_door_same_material": measure_sheet.get("spec_door_same_material"),
                            "default_spec_door_same_material": measure_sheet.get("default_spec_door_same_material"),
                            "spec_door_same_frame_color": measure_sheet.get("spec_door_same_frame_color"),
                            "default_spec_door_same_frame_color": measure_sheet.get("default_spec_door_same_frame_color"),
                            "spec_door_same_glass_rating": measure_sheet.get("spec_door_same_glass_rating"),
                            "default_spec_door_same_glass_rating": measure_sheet.get("default_spec_door_same_glass_rating"),
                            "spec_door_same_glass_makeup": measure_sheet.get("spec_door_same_glass_makeup"),
                            "default_spec_door_same_glass_makeup": measure_sheet.get("default_spec_door_same_glass_makeup"),
                            "spec_door_same_glass_color": measure_sheet.get("spec_door_same_glass_color"),
                            "default_spec_door_same_glass_color": measure_sheet.get("default_spec_door_same_glass_color"),
                            "spec_door_same_privacy_glass": measure_sheet.get("spec_door_same_privacy_glass"),
                            "default_spec_door_same_privacy_glass": measure_sheet.get("default_spec_door_same_privacy_glass"),
                            "spec_door_same_hardware_finish": measure_sheet.get("spec_door_same_hardware_finish"),
                            "default_spec_door_same_hardware_finish": measure_sheet.get("default_spec_door_same_hardware_finish"),
                            "spec_door_same_bore_prep": measure_sheet.get("spec_door_same_bore_prep"),
                            "default_spec_door_same_bore_prep": measure_sheet.get("default_spec_door_same_bore_prep"),
                            "spec_door_same_prefinish": measure_sheet.get("spec_door_same_prefinish"),
                            "default_spec_door_same_prefinish": measure_sheet.get("default_spec_door_same_prefinish"),
                            "spec_door_same_tempered_glass": measure_sheet.get("spec_door_same_tempered_glass"),
                            "default_spec_door_same_tempered_glass": measure_sheet.get("default_spec_door_same_tempered_glass")
                        }
                    },
                    "line_items": line_items
                }
            else:
                # Try converting to integer if it's a numeric string
                try:
                    int_measure_id = int(measure_id)
                    result = self.measure_search.search_by_id(str(int_measure_id), include_customer_data=True)
                    
                    if result["success"] and result["data"]:
                        measure_sheet = result["data"][0]
                        measure_sheet = self._inject_change_order_badge(measure_sheet)
                        
                        # Get initial line items only (for Initial Measure Sheet)
                        line_items_result = self.measure_search.get_initial_line_items(measure_sheet["measure_sheet_id"])
                        line_items = line_items_result.get("data", []) if line_items_result["success"] else []
                        
                        return {
                            "success": True,
                            "measure_sheet": measure_sheet,
                            "customer_data": {
                                "first_name": measure_sheet["customer_first_name"],
                                "last_name": measure_sheet["customer_last_name"],
                                "email": measure_sheet["customer_email"],
                                "phone": measure_sheet["customer_phone"]
                            },
                            "property_data": {
                                "address": measure_sheet.get("property_address", ""),
                                "city": measure_sheet.get("property_city", ""),
                                "state": measure_sheet.get("property_state", ""),
                                "zip": measure_sheet.get("property_zip", ""),
                                "nickname": measure_sheet.get("property_nickname", "")
                            },
                            "sheet_data": {
                                "measure_sheet_id": measure_sheet["measure_sheet_id"],
                                "project_number": measure_sheet.get("project_number", ""),
                                "version": measure_sheet.get("version", ""),
                                "measure_status": measure_sheet["measure_status"],
                                "created_at": measure_sheet["created_at"],
                                "created_by": measure_sheet["created_by"],
                                "general_notes": measure_sheet["general_notes"],
                                "manufacturers": measure_sheet["manufacturers"],
                                "defaults": {
                                    "includes_windows": measure_sheet.get("includes_windows"),
                                    "includes_sgd": measure_sheet.get("includes_sgd"),
                                    "includes_swing_door": measure_sheet.get("includes_swing_door"),
                                    "includes_spec_door": measure_sheet.get("includes_spec_door"),
                                    "window_same_material": measure_sheet.get("window_same_material"),
                                    "default_window_same_material": measure_sheet.get("default_window_same_material"),
                                    "window_same_glass_rating": measure_sheet.get("window_same_glass_rating"),
                                    "default_window_same_glass_rating": measure_sheet.get("default_window_same_glass_rating"),
                                    "window_same_frame_color": measure_sheet.get("window_same_frame_color"),
                                    "default_window_same_frame_color": measure_sheet.get("default_window_same_frame_color"),
                                    "window_same_install_method": measure_sheet.get("window_same_install_method"),
                                    "default_window_same_install_method": measure_sheet.get("default_window_same_install_method"),
                                    "sgd_same_material": measure_sheet.get("sgd_same_material"),
                                    "default_sgd_same_material": measure_sheet.get("default_sgd_same_material"),
                                    "sgd_same_glass_rating": measure_sheet.get("sgd_same_glass_rating"),
                                    "default_sgd_same_glass_rating": measure_sheet.get("default_sgd_same_glass_rating"),
                                    "sgd_same_hardware_finish": measure_sheet.get("sgd_same_hardware_finish"),
                                    "default_sgd_same_hardware_finish": measure_sheet.get("default_sgd_same_hardware_finish"),
                                    "sgd_same_frame_color": measure_sheet.get("sgd_same_frame_color"),
                                    "default_sgd_same_frame_color": measure_sheet.get("default_sgd_same_frame_color"),
                                    "swing_door_same_prefinish": measure_sheet.get("swing_door_same_prefinish"),
                                    "default_swing_door_same_prefinish": measure_sheet.get("default_swing_door_same_prefinish"),
                                    "swing_door_same_hardware_finish": measure_sheet.get("swing_door_same_hardware_finish"),
                                    "default_swing_door_same_hardware_finish": measure_sheet.get("default_swing_door_same_hardware_finish"),
                                    "swing_door_same_bore_prep": measure_sheet.get("swing_door_same_bore_prep"),
                                    "default_swing_door_same_bore_prep": measure_sheet.get("default_swing_door_same_bore_prep"),
                                    "spec_door_same_prefinish": measure_sheet.get("spec_door_same_prefinish"),
                                    "default_spec_door_same_prefinish": measure_sheet.get("default_spec_door_same_prefinish"),
                                    "spec_door_same_hardware_finish": measure_sheet.get("spec_door_same_hardware_finish"),
                                    "default_spec_door_same_hardware_finish": measure_sheet.get("default_spec_door_same_hardware_finish"),
                                    "spec_door_same_bore_prep": measure_sheet.get("spec_door_same_bore_prep"),
                                    "default_spec_door_same_bore_prep": measure_sheet.get("default_spec_door_same_bore_prep")
                                }
                            },
                            "line_items": line_items
                        }
                except ValueError:
                    pass  # measure_id is not a number
                
                return {
                    "success": False,
                    "error": "Measure sheet not found",
                    "message": f"No measure sheet found with ID: {measure_id}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve measure sheet for form population"
            }
    
    def get_search_suggestions(self, search_term: str, search_type: str = "customer") -> dict:
        """Get search suggestions based on partial input"""
        try:
            if search_type == "customer":
                # Search for customer names that match the partial term
                result = self.measure_search.search_by_customer(search_term, limit=10)
                
                if result["success"]:
                    # Extract unique customer names
                    customers = {}
                    for item in result["data"]:
                        customer_key = f"{item['customer_first_name']} {item['customer_last_name']}"
                        if customer_key not in customers:
                            customers[customer_key] = {
                                "name": customer_key,
                                "email": item["customer_email"],
                                "measure_sheet_id": item["measure_sheet_id"]
                            }
                    
                    return {
                        "success": True,
                        "suggestions": list(customers.values())
                    }
            
            return {
                "success": False,
                "error": "Invalid search type for suggestions",
                "message": "Only 'customer' search type supports suggestions"
            }
            
        except Exception as e:
                            return {
                    "success": False,
                    "error": str(e),
                    "message": "Failed to get search suggestions"
                }
    
    def select_version_for_form_population(self, measure_sheet_id: str) -> dict:
        """Select a specific version for form population"""
        try:
            # Get the specific measure sheet by ID
            result = self.measure_search.search_by_id(measure_sheet_id, include_customer_data=True)
            
            if result["success"] and result["data"]:
                measure_sheet = result["data"][0]
                measure_sheet = self._inject_change_order_badge(measure_sheet)
                
                # Get line items for initial measures only
                line_items_result = self.measure_search.get_initial_line_items(measure_sheet["measure_sheet_id"])
                line_items = line_items_result.get("data", []) if line_items_result["success"] else []
                
                # Format for form population
                return {
                    "success": True,
                    "measure_sheet": measure_sheet,
                    "customer_data": {
                        "first_name": measure_sheet["customer_first_name"],
                        "last_name": measure_sheet["customer_last_name"],
                        "email": measure_sheet["customer_email"],
                        "phone": measure_sheet["customer_phone"]
                    },
                    "property_data": {
                        "address": measure_sheet.get("property_address", ""),
                        "city": measure_sheet.get("property_city", ""),
                        "state": measure_sheet.get("property_state", ""),
                        "zip": measure_sheet.get("property_zip", ""),
                        "nickname": measure_sheet.get("property_nickname", "")
                    },
                    "sheet_data": {
                        "measure_sheet_id": measure_sheet["measure_sheet_id"],
                        "branch": measure_sheet.get("branch", "Tampa"),
                        "project_number": measure_sheet.get("project_number", ""),
                        "version": measure_sheet.get("version", ""),
                        "measure_status": measure_sheet["measure_status"],
                        "created_at": measure_sheet["created_at"],
                        "created_by": measure_sheet["created_by"],
                        "general_notes": measure_sheet["general_notes"],
                        "manufacturers": measure_sheet["manufacturers"],
                        "lift_scaffold": measure_sheet.get("lift_scaffold", False),
                        "pool_screen": measure_sheet.get("pool_screen", False),
                        "roof_access": measure_sheet.get("roof_access", False),
                        "finance": measure_sheet.get("finance", False),
                        "defaults": {
                            "includes_windows": measure_sheet.get("includes_windows"),
                            "includes_sgd": measure_sheet.get("includes_sgd"),
                            "includes_swing_door": measure_sheet.get("includes_swing_door"),
                            "includes_spec_door": measure_sheet.get("includes_spec_door"),
                            "window_same_material": measure_sheet.get("window_same_material"),
                            "default_window_same_material": measure_sheet.get("default_window_same_material"),
                            "window_same_glass_rating": measure_sheet.get("window_same_glass_rating"),
                            "default_window_same_glass_rating": measure_sheet.get("default_window_same_glass_rating"),
                            "window_same_glass_makeup": measure_sheet.get("window_same_glass_makeup"),
                            "default_window_same_glass_makeup": measure_sheet.get("default_window_same_glass_makeup"),
                            "window_same_glass_color": measure_sheet.get("window_same_glass_color"),
                            "default_window_same_glass_color": measure_sheet.get("default_window_same_glass_color"),
                            "window_same_privacy_glass": measure_sheet.get("window_same_privacy_glass"),
                            "default_window_same_privacy_glass": measure_sheet.get("default_window_same_privacy_glass"),
                            "window_same_frame_color": measure_sheet.get("window_same_frame_color"),
                            "default_window_same_frame_color": measure_sheet.get("default_window_same_frame_color"),
                            "window_same_install_method": measure_sheet.get("window_same_install_method"),
                            "default_window_same_install_method": measure_sheet.get("default_window_same_install_method"),
                            "window_same_tempered_glass": measure_sheet.get("window_same_tempered_glass"),
                            "default_window_same_tempered_glass": measure_sheet.get("default_window_same_tempered_glass"),
                            "sgd_same_material": measure_sheet.get("sgd_same_material"),
                            "default_sgd_same_material": measure_sheet.get("default_sgd_same_material"),
                            "sgd_same_glass_rating": measure_sheet.get("sgd_same_glass_rating"),
                            "default_sgd_same_glass_rating": measure_sheet.get("default_sgd_same_glass_rating"),
                            "sgd_same_glass_makeup": measure_sheet.get("sgd_same_glass_makeup"),
                            "default_sgd_same_glass_makeup": measure_sheet.get("default_sgd_same_glass_makeup"),
                            "sgd_same_glass_color": measure_sheet.get("sgd_same_glass_color"),
                            "default_sgd_same_glass_color": measure_sheet.get("default_sgd_same_glass_color"),
                            "sgd_same_privacy_glass": measure_sheet.get("sgd_same_privacy_glass"),
                            "default_sgd_same_privacy_glass": measure_sheet.get("default_sgd_same_privacy_glass"),
                            "sgd_same_hardware_finish": measure_sheet.get("sgd_same_hardware_finish"),
                            "default_sgd_same_hardware_finish": measure_sheet.get("default_sgd_same_hardware_finish"),
                            "sgd_same_frame_color": measure_sheet.get("sgd_same_frame_color"),
                            "default_sgd_same_frame_color": measure_sheet.get("default_sgd_same_frame_color"),
                            "sgd_same_tempered_glass": measure_sheet.get("sgd_same_tempered_glass"),
                            "default_sgd_same_tempered_glass": measure_sheet.get("default_sgd_same_tempered_glass"),
                            "sgd_same_finish": measure_sheet.get("sgd_same_finish"),
                            "default_sgd_same_finish": measure_sheet.get("default_sgd_same_finish"),
                            # Swing Door defaults (all 10 fields)
                            "swing_door_same_material": measure_sheet.get("swing_door_same_material"),
                            "default_swing_door_same_material": measure_sheet.get("default_swing_door_same_material"),
                            "swing_door_same_frame_color": measure_sheet.get("swing_door_same_frame_color"),
                            "default_swing_door_same_frame_color": measure_sheet.get("default_swing_door_same_frame_color"),
                            "swing_door_same_glass_rating": measure_sheet.get("swing_door_same_glass_rating"),
                            "default_swing_door_same_glass_rating": measure_sheet.get("default_swing_door_same_glass_rating"),
                            "swing_door_same_glass_makeup": measure_sheet.get("swing_door_same_glass_makeup"),
                            "default_swing_door_same_glass_makeup": measure_sheet.get("default_swing_door_same_glass_makeup"),
                            "swing_door_same_glass_color": measure_sheet.get("swing_door_same_glass_color"),
                            "default_swing_door_same_glass_color": measure_sheet.get("default_swing_door_same_glass_color"),
                            "swing_door_same_privacy_glass": measure_sheet.get("swing_door_same_privacy_glass"),
                            "default_swing_door_same_privacy_glass": measure_sheet.get("default_swing_door_same_privacy_glass"),
                            "swing_door_same_hardware_finish": measure_sheet.get("swing_door_same_hardware_finish"),
                            "default_swing_door_same_hardware_finish": measure_sheet.get("default_swing_door_same_hardware_finish"),
                            "swing_door_same_bore_prep": measure_sheet.get("swing_door_same_bore_prep"),
                            "default_swing_door_same_bore_prep": measure_sheet.get("default_swing_door_same_bore_prep"),
                            "swing_door_same_prefinish": measure_sheet.get("swing_door_same_prefinish"),
                            "default_swing_door_same_prefinish": measure_sheet.get("default_swing_door_same_prefinish"),
                            "swing_door_same_tempered_glass": measure_sheet.get("swing_door_same_tempered_glass"),
                            "default_swing_door_same_tempered_glass": measure_sheet.get("default_swing_door_same_tempered_glass"),
                            # Specialty Door defaults (all 9 fields)
                            "spec_door_same_material": measure_sheet.get("spec_door_same_material"),
                            "default_spec_door_same_material": measure_sheet.get("default_spec_door_same_material"),
                            "spec_door_same_frame_color": measure_sheet.get("spec_door_same_frame_color"),
                            "default_spec_door_same_frame_color": measure_sheet.get("default_spec_door_same_frame_color"),
                            "spec_door_same_glass_rating": measure_sheet.get("spec_door_same_glass_rating"),
                            "default_spec_door_same_glass_rating": measure_sheet.get("default_spec_door_same_glass_rating"),
                            "spec_door_same_glass_makeup": measure_sheet.get("spec_door_same_glass_makeup"),
                            "default_spec_door_same_glass_makeup": measure_sheet.get("default_spec_door_same_glass_makeup"),
                            "spec_door_same_glass_color": measure_sheet.get("spec_door_same_glass_color"),
                            "default_spec_door_same_glass_color": measure_sheet.get("default_spec_door_same_glass_color"),
                            "spec_door_same_privacy_glass": measure_sheet.get("spec_door_same_privacy_glass"),
                            "default_spec_door_same_privacy_glass": measure_sheet.get("default_spec_door_same_privacy_glass"),
                            "spec_door_same_hardware_finish": measure_sheet.get("spec_door_same_hardware_finish"),
                            "default_spec_door_same_hardware_finish": measure_sheet.get("default_spec_door_same_hardware_finish"),
                            "spec_door_same_bore_prep": measure_sheet.get("spec_door_same_bore_prep"),
                            "default_spec_door_same_bore_prep": measure_sheet.get("default_spec_door_same_bore_prep"),
                            "spec_door_same_prefinish": measure_sheet.get("spec_door_same_prefinish"),
                            "default_spec_door_same_prefinish": measure_sheet.get("default_spec_door_same_prefinish"),
                            "spec_door_same_tempered_glass": measure_sheet.get("spec_door_same_tempered_glass"),
                            "default_spec_door_same_tempered_glass": measure_sheet.get("default_spec_door_same_tempered_glass")
                        }
                    },
                    "line_items": line_items
                }
            else:
                return {
                    "success": False,
                    "error": "Measure sheet not found",
                    "message": f"No measure sheet found with ID: {measure_sheet_id}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve measure sheet for form population"
            }

    def search_for_final_measure_population(self, measure_id: str) -> dict:
        """Specialized search for final measure sheet population with both Initial and Final data"""
        try:
            # Normalize measure ID to support M-, P-, or numeric formats
            # Convert M-11111 to P-11111 for database lookup
            if measure_id and str(measure_id).strip().upper().startswith('M-'):
                measure_id = 'P-' + str(measure_id).strip()[2:]

            # Try the measure_id as provided (now supports both measure_sheet_id and project_number)
            result = self.measure_search.search_by_id(measure_id, include_customer_data=True)
            
            if result["success"] and result["data"]:
                # Check if we have multiple results (multiple versions of same project)
                if len(result["data"]) > 1:
                    # Multiple versions found - return them for user selection
                    return {
                        "success": True,
                        "multiple_versions": True,
                        "versions": result["data"],
                        "message": f"Found {len(result['data'])} versions for this search. Please select a specific version."
                    }
                
                # Single result - proceed as before
                measure_sheet = result["data"][0]
                measure_sheet = self._inject_change_order_badge(measure_sheet)

                # Note: We no longer block access to non-finalized measure sheets at the API level
                # The frontend will display an inline warning and disable buttons if not finalized
                # This allows users to view the data even if the initial measure is in Draft status

                # Set final measure status to "In Progress" if it's "Not Started" AND measure is finalized
                if measure_sheet.get("measure_status") == "Finalized" and measure_sheet.get("final_measure_status") == "Not Started":
                    try:
                        from src.core.services.status_management_service import StatusManagementService
                        status_service = StatusManagementService()
                        success, message = status_service.update_final_status(
                            measure_sheet["measure_sheet_id"], 
                            "In Progress", 
                            "System",
                            "Final measure sheet accessed for editing"
                        )
                        if success:
                            measure_sheet["final_measure_status"] = "In Progress"
                    except Exception as e:
                        print(f"WARNING: Could not update final measure status: {str(e)}")
                
                # Get all line items (both Initial and Final) for Final Measure Sheet
                line_items_result = self.measure_search.get_all_line_items(measure_sheet["measure_sheet_id"])
                line_items = line_items_result.get("data", []) if line_items_result["success"] else []
                
                # Format for form population
                return {
                    "success": True,
                    "measure_sheet": measure_sheet,
                    "customer_data": {
                        "first_name": measure_sheet["customer_first_name"],
                        "last_name": measure_sheet["customer_last_name"],
                        "email": measure_sheet["customer_email"],
                        "phone": measure_sheet["customer_phone"]
                    },
                    "property_data": {
                        "address": measure_sheet.get("property_address", ""),
                        "city": measure_sheet.get("property_city", ""),
                        "state": measure_sheet.get("property_state", ""),
                        "zip": measure_sheet.get("property_zip", ""),
                        "nickname": measure_sheet.get("property_nickname", "")
                    },
                    "sheet_data": {
                        "measure_sheet_id": measure_sheet["measure_sheet_id"],
                        "branch": measure_sheet.get("branch", "Tampa"),
                        "project_number": measure_sheet.get("project_number", ""),
                        "version": measure_sheet.get("version", ""),
                        "measure_status": measure_sheet["measure_status"],
                        "created_at": measure_sheet["created_at"],
                        "created_by": measure_sheet["created_by"],
                        "general_notes": measure_sheet["general_notes"],
                        "manufacturers": measure_sheet["manufacturers"],
                        "lift_scaffold": measure_sheet.get("lift_scaffold", False),
                        "pool_screen": measure_sheet.get("pool_screen", False),
                        "roof_access": measure_sheet.get("roof_access", False),
                        "finance": measure_sheet.get("finance", False),
                        "defaults": {
                            "includes_windows": measure_sheet.get("includes_windows"),
                            "includes_sgd": measure_sheet.get("includes_sgd"),
                            "includes_swing_door": measure_sheet.get("includes_swing_door"),
                            "includes_spec_door": measure_sheet.get("includes_spec_door"),
                            "window_same_material": measure_sheet.get("window_same_material"),
                            "default_window_same_material": measure_sheet.get("default_window_same_material"),
                            "window_same_glass_rating": measure_sheet.get("window_same_glass_rating"),
                            "default_window_same_glass_rating": measure_sheet.get("default_window_same_glass_rating"),
                            "window_same_glass_makeup": measure_sheet.get("window_same_glass_makeup"),
                            "default_window_same_glass_makeup": measure_sheet.get("default_window_same_glass_makeup"),
                            "window_same_glass_color": measure_sheet.get("window_same_glass_color"),
                            "default_window_same_glass_color": measure_sheet.get("default_window_same_glass_color"),
                            "window_same_privacy_glass": measure_sheet.get("window_same_privacy_glass"),
                            "default_window_same_privacy_glass": measure_sheet.get("default_window_same_privacy_glass"),
                            "window_same_frame_color": measure_sheet.get("window_same_frame_color"),
                            "default_window_same_frame_color": measure_sheet.get("default_window_same_frame_color"),
                            "window_same_install_method": measure_sheet.get("window_same_install_method"),
                            "default_window_same_install_method": measure_sheet.get("default_window_same_install_method"),
                            "window_same_tempered_glass": measure_sheet.get("window_same_tempered_glass"),
                            "default_window_same_tempered_glass": measure_sheet.get("default_window_same_tempered_glass"),
                            "sgd_same_material": measure_sheet.get("sgd_same_material"),
                            "default_sgd_same_material": measure_sheet.get("default_sgd_same_material"),
                            "sgd_same_glass_rating": measure_sheet.get("sgd_same_glass_rating"),
                            "default_sgd_same_glass_rating": measure_sheet.get("default_sgd_same_glass_rating"),
                            "sgd_same_glass_makeup": measure_sheet.get("sgd_same_glass_makeup"),
                            "default_sgd_same_glass_makeup": measure_sheet.get("default_sgd_same_glass_makeup"),
                            "sgd_same_glass_color": measure_sheet.get("sgd_same_glass_color"),
                            "default_sgd_same_glass_color": measure_sheet.get("default_sgd_same_glass_color"),
                            "sgd_same_privacy_glass": measure_sheet.get("sgd_same_privacy_glass"),
                            "default_sgd_same_privacy_glass": measure_sheet.get("default_sgd_same_privacy_glass"),
                            "sgd_same_hardware_finish": measure_sheet.get("sgd_same_hardware_finish"),
                            "default_sgd_same_hardware_finish": measure_sheet.get("default_sgd_same_hardware_finish"),
                            "sgd_same_frame_color": measure_sheet.get("sgd_same_frame_color"),
                            "default_sgd_same_frame_color": measure_sheet.get("default_sgd_same_frame_color"),
                            "sgd_same_tempered_glass": measure_sheet.get("sgd_same_tempered_glass"),
                            "default_sgd_same_tempered_glass": measure_sheet.get("default_sgd_same_tempered_glass"),
                            "sgd_same_finish": measure_sheet.get("sgd_same_finish"),
                            "default_sgd_same_finish": measure_sheet.get("default_sgd_same_finish"),
                            # Swing Door defaults (all 10 fields)
                            "swing_door_same_material": measure_sheet.get("swing_door_same_material"),
                            "default_swing_door_same_material": measure_sheet.get("default_swing_door_same_material"),
                            "swing_door_same_frame_color": measure_sheet.get("swing_door_same_frame_color"),
                            "default_swing_door_same_frame_color": measure_sheet.get("default_swing_door_same_frame_color"),
                            "swing_door_same_glass_rating": measure_sheet.get("swing_door_same_glass_rating"),
                            "default_swing_door_same_glass_rating": measure_sheet.get("default_swing_door_same_glass_rating"),
                            "swing_door_same_glass_makeup": measure_sheet.get("swing_door_same_glass_makeup"),
                            "default_swing_door_same_glass_makeup": measure_sheet.get("default_swing_door_same_glass_makeup"),
                            "swing_door_same_glass_color": measure_sheet.get("swing_door_same_glass_color"),
                            "default_swing_door_same_glass_color": measure_sheet.get("default_swing_door_same_glass_color"),
                            "swing_door_same_privacy_glass": measure_sheet.get("swing_door_same_privacy_glass"),
                            "default_swing_door_same_privacy_glass": measure_sheet.get("default_swing_door_same_privacy_glass"),
                            "swing_door_same_hardware_finish": measure_sheet.get("swing_door_same_hardware_finish"),
                            "default_swing_door_same_hardware_finish": measure_sheet.get("default_swing_door_same_hardware_finish"),
                            "swing_door_same_bore_prep": measure_sheet.get("swing_door_same_bore_prep"),
                            "default_swing_door_same_bore_prep": measure_sheet.get("default_swing_door_same_bore_prep"),
                            "swing_door_same_prefinish": measure_sheet.get("swing_door_same_prefinish"),
                            "default_swing_door_same_prefinish": measure_sheet.get("default_swing_door_same_prefinish"),
                            "swing_door_same_tempered_glass": measure_sheet.get("swing_door_same_tempered_glass"),
                            "default_swing_door_same_tempered_glass": measure_sheet.get("default_swing_door_same_tempered_glass"),
                            # Specialty Door defaults (all 9 fields)
                            "spec_door_same_material": measure_sheet.get("spec_door_same_material"),
                            "default_spec_door_same_material": measure_sheet.get("default_spec_door_same_material"),
                            "spec_door_same_frame_color": measure_sheet.get("spec_door_same_frame_color"),
                            "default_spec_door_same_frame_color": measure_sheet.get("default_spec_door_same_frame_color"),
                            "spec_door_same_glass_rating": measure_sheet.get("spec_door_same_glass_rating"),
                            "default_spec_door_same_glass_rating": measure_sheet.get("default_spec_door_same_glass_rating"),
                            "spec_door_same_glass_makeup": measure_sheet.get("spec_door_same_glass_makeup"),
                            "default_spec_door_same_glass_makeup": measure_sheet.get("default_spec_door_same_glass_makeup"),
                            "spec_door_same_glass_color": measure_sheet.get("spec_door_same_glass_color"),
                            "default_spec_door_same_glass_color": measure_sheet.get("default_spec_door_same_glass_color"),
                            "spec_door_same_privacy_glass": measure_sheet.get("spec_door_same_privacy_glass"),
                            "default_spec_door_same_privacy_glass": measure_sheet.get("default_spec_door_same_privacy_glass"),
                            "spec_door_same_hardware_finish": measure_sheet.get("spec_door_same_hardware_finish"),
                            "default_spec_door_same_hardware_finish": measure_sheet.get("default_spec_door_same_hardware_finish"),
                            "spec_door_same_bore_prep": measure_sheet.get("spec_door_same_bore_prep"),
                            "default_spec_door_same_bore_prep": measure_sheet.get("default_spec_door_same_bore_prep"),
                            "spec_door_same_prefinish": measure_sheet.get("spec_door_same_prefinish"),
                            "default_spec_door_same_prefinish": measure_sheet.get("default_spec_door_same_prefinish"),
                            "spec_door_same_tempered_glass": measure_sheet.get("spec_door_same_tempered_glass"),
                            "default_spec_door_same_tempered_glass": measure_sheet.get("default_spec_door_same_tempered_glass")
                        }
                    },
                    "line_items": line_items
                }
            else:
                # Try converting to integer if it's a numeric string
                try:
                    int_measure_id = int(measure_id)
                    result = self.measure_search.search_by_id(str(int_measure_id), include_customer_data=True)
                    
                    if result["success"] and result["data"]:
                        measure_sheet = result["data"][0]
                        measure_sheet = self._inject_change_order_badge(measure_sheet)
                        
                        # Get all line items (both Initial and Final) for Final Measure Sheet
                        line_items_result = self.measure_search.get_all_line_items(measure_sheet["measure_sheet_id"])
                        line_items = line_items_result.get("data", []) if line_items_result["success"] else []
                        
                        return {
                            "success": True,
                            "measure_sheet": measure_sheet,
                            "customer_data": {
                                "first_name": measure_sheet["customer_first_name"],
                                "last_name": measure_sheet["customer_last_name"],
                                "email": measure_sheet["customer_email"],
                                "phone": measure_sheet["customer_phone"]
                            },
                            "property_data": {
                                "address": measure_sheet.get("property_address", ""),
                                "city": measure_sheet.get("property_city", ""),
                                "state": measure_sheet.get("property_state", ""),
                                "zip": measure_sheet.get("property_zip", ""),
                                "nickname": measure_sheet.get("property_nickname", "")
                            },
                            "sheet_data": {
                                "measure_sheet_id": measure_sheet["measure_sheet_id"],
                                "project_number": measure_sheet.get("project_number", ""),
                                "version": measure_sheet.get("version", ""),
                                "measure_status": measure_sheet["measure_status"],
                                "created_at": measure_sheet["created_at"],
                                "created_by": measure_sheet["created_by"],
                                "general_notes": measure_sheet["general_notes"],
                                "manufacturers": measure_sheet["manufacturers"],
                                "defaults": {
                                    "includes_windows": measure_sheet.get("includes_windows"),
                                    "includes_sgd": measure_sheet.get("includes_sgd"),
                                    "includes_swing_door": measure_sheet.get("includes_swing_door"),
                                    "includes_spec_door": measure_sheet.get("includes_spec_door"),
                                    "window_same_material": measure_sheet.get("window_same_material"),
                                    "default_window_same_material": measure_sheet.get("default_window_same_material"),
                                    "window_same_glass_rating": measure_sheet.get("window_same_glass_rating"),
                                    "default_window_same_glass_rating": measure_sheet.get("default_window_same_glass_rating"),
                                    "window_same_frame_color": measure_sheet.get("window_same_frame_color"),
                                    "default_window_same_frame_color": measure_sheet.get("default_window_same_frame_color"),
                                    "window_same_install_method": measure_sheet.get("window_same_install_method"),
                                    "default_window_same_install_method": measure_sheet.get("default_window_same_install_method"),
                                    "sgd_same_material": measure_sheet.get("sgd_same_material"),
                                    "default_sgd_same_material": measure_sheet.get("default_sgd_same_material"),
                                    "sgd_same_glass_rating": measure_sheet.get("sgd_same_glass_rating"),
                                    "default_sgd_same_glass_rating": measure_sheet.get("default_sgd_same_glass_rating"),
                                    "sgd_same_hardware_finish": measure_sheet.get("sgd_same_hardware_finish"),
                                    "default_sgd_same_hardware_finish": measure_sheet.get("default_sgd_same_hardware_finish"),
                                    "sgd_same_frame_color": measure_sheet.get("sgd_same_frame_color"),
                                    "default_sgd_same_frame_color": measure_sheet.get("default_sgd_same_frame_color"),
                                    "swing_door_same_prefinish": measure_sheet.get("swing_door_same_prefinish"),
                                    "default_swing_door_same_prefinish": measure_sheet.get("default_swing_door_same_prefinish"),
                                    "swing_door_same_hardware_finish": measure_sheet.get("swing_door_same_hardware_finish"),
                                    "default_swing_door_same_hardware_finish": measure_sheet.get("default_swing_door_same_hardware_finish"),
                                    "swing_door_same_bore_prep": measure_sheet.get("swing_door_same_bore_prep"),
                                    "default_swing_door_same_bore_prep": measure_sheet.get("default_swing_door_same_bore_prep"),
                                    "spec_door_same_prefinish": measure_sheet.get("spec_door_same_prefinish"),
                                    "default_spec_door_same_prefinish": measure_sheet.get("default_spec_door_same_prefinish"),
                                    "spec_door_same_hardware_finish": measure_sheet.get("spec_door_same_hardware_finish"),
                                    "default_spec_door_same_hardware_finish": measure_sheet.get("default_spec_door_same_hardware_finish"),
                                    "spec_door_same_bore_prep": measure_sheet.get("spec_door_same_bore_prep"),
                                    "default_spec_door_same_bore_prep": measure_sheet.get("default_spec_door_same_bore_prep")
                                }
                            },
                            "line_items": line_items
                        }
                    else:
                        return {
                            "success": False,
                            "error": "Measure sheet not found",
                            "message": f"No measure sheet found with ID: {measure_id}"
                        }
                except ValueError:
                    return {
                        "success": False,
                        "error": "Invalid measure ID",
                        "message": f"Invalid measure ID format: {measure_id}"
                    }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Search operation failed"
            }
