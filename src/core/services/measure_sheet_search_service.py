#!/usr/bin/env python3
"""
Measure Sheet Search Service for STH_ERP_V2
Provides search functionality for measure sheets
"""

from typing import Dict, List, Optional
from sqlalchemy import text
import json
from .base_search_service import BaseSearchService

class MeasureSheetSearchService(BaseSearchService):
    """Search service for measure sheets"""
    
    def search_by_id(self, measure_id: str, include_customer_data: bool = True) -> dict:
        """Search measure sheet by ID with optional customer data"""
        if include_customer_data:
            query = """
            SELECT
                ms.measure_sheet_id,
                ms.branch,
                ms.project_number,
                ms.version,
                ms.measure_status,
                ms.final_measure_status,
                ms.created_at,
                ms.created_by,
                ms.general_notes,
                ms.final_notes,
                ms.manufacturers,
                ms.lift_scaffold,
                ms.pool_screen,
                ms.roof_access,
                ms.finance,
                ms.includes_windows,
                ms.includes_sgd,
                ms.includes_swing_door,
                ms.includes_spec_door,
                ms.window_same_material,
                ms.default_window_same_material,
                ms.window_same_glass_rating,
                ms.default_window_same_glass_rating,
                ms.window_same_frame_color,
                ms.default_window_same_frame_color,
                ms.window_same_install_method,
                ms.default_window_same_install_method,
                ms.window_same_glass_makeup,
                ms.default_window_same_glass_makeup,
                ms.window_same_glass_color,
                ms.default_window_same_glass_color,
                ms.window_same_privacy_glass,
                ms.default_window_same_privacy_glass,
                ms.window_same_tempered_glass,
                ms.default_window_same_tempered_glass,
                ms.sgd_same_material,
                ms.default_sgd_same_material,
                ms.sgd_same_glass_rating,
                ms.default_sgd_same_glass_rating,
                ms.sgd_same_hardware_finish,
                ms.default_sgd_same_hardware_finish,
                ms.sgd_same_frame_color,
                ms.default_sgd_same_frame_color,
                ms.sgd_same_glass_makeup,
                ms.default_sgd_same_glass_makeup,
                ms.sgd_same_glass_color,
                ms.default_sgd_same_glass_color,
                ms.sgd_same_tempered_glass,
                ms.default_sgd_same_tempered_glass,
                ms.swing_door_same_material,
                ms.default_swing_door_same_material,
                ms.swing_door_same_frame_color,
                ms.default_swing_door_same_frame_color,
                ms.swing_door_same_glass_rating,
                ms.default_swing_door_same_glass_rating,
                ms.swing_door_same_glass_makeup,
                ms.default_swing_door_same_glass_makeup,
                ms.swing_door_same_glass_color,
                ms.default_swing_door_same_glass_color,
                ms.swing_door_same_privacy_glass,
                ms.default_swing_door_same_privacy_glass,
                ms.swing_door_same_hardware_finish,
                ms.default_swing_door_same_hardware_finish,
                ms.swing_door_same_bore_prep,
                ms.default_swing_door_same_bore_prep,
                ms.swing_door_same_prefinish,
                ms.default_swing_door_same_prefinish,
                ms.swing_door_same_tempered_glass,
                ms.default_swing_door_same_tempered_glass,
                ms.spec_door_same_material,
                ms.default_spec_door_same_material,
                ms.spec_door_same_frame_color,
                ms.default_spec_door_same_frame_color,
                ms.spec_door_same_glass_rating,
                ms.default_spec_door_same_glass_rating,
                ms.spec_door_same_glass_makeup,
                ms.default_spec_door_same_glass_makeup,
                ms.spec_door_same_glass_color,
                ms.default_spec_door_same_glass_color,
                ms.spec_door_same_privacy_glass,
                ms.default_spec_door_same_privacy_glass,
                ms.spec_door_same_hardware_finish,
                ms.default_spec_door_same_hardware_finish,
                ms.spec_door_same_bore_prep,
                ms.default_spec_door_same_bore_prep,
                ms.spec_door_same_prefinish,
                ms.default_spec_door_same_prefinish,
                ms.spec_door_same_tempered_glass,
                ms.default_spec_door_same_tempered_glass,
                c.first_name,
                c.last_name,
                c.email,
                c.primary_phone as phone,
                -- Property fields
                NULL as property_nickname,
                p.address as property_address,
                NULL as property_address2,
                p.city as property_city,
                p.state as property_state,
                p.zip as property_zip,
                NULL as property_country
            FROM measure_sheets ms
            JOIN customers c ON ms.customer_id = c.customer_id
            LEFT JOIN properties p ON ms.property_id = p.property_id
            WHERE ms.measure_sheet_id = :measure_id OR ms.project_number = :measure_id
            """
        else:
            query = """
            SELECT
                ms.measure_sheet_id,
                ms.branch,
                ms.project_number,
                ms.version,
                ms.measure_status,
                ms.final_measure_status,
                ms.created_at,
                ms.created_by,
                ms.general_notes,
                ms.final_notes,
                ms.manufacturers,
                ms.lift_scaffold,
                ms.pool_screen,
                ms.roof_access,
                ms.finance,
                ms.includes_windows,
                ms.includes_sgd,
                ms.includes_swing_door,
                ms.includes_spec_door,
                ms.window_same_material,
                ms.default_window_same_material,
                ms.window_same_glass_rating,
                ms.default_window_same_glass_rating,
                ms.window_same_frame_color,
                ms.default_window_same_frame_color,
                ms.window_same_install_method,
                ms.default_window_same_install_method,
                ms.window_same_glass_makeup,
                ms.default_window_same_glass_makeup,
                ms.window_same_glass_color,
                ms.default_window_same_glass_color,
                ms.window_same_privacy_glass,
                ms.default_window_same_privacy_glass,
                ms.window_same_tempered_glass,
                ms.default_window_same_tempered_glass,
                ms.sgd_same_material,
                ms.default_sgd_same_material,
                ms.sgd_same_glass_rating,
                ms.default_sgd_same_glass_rating,
                ms.sgd_same_hardware_finish,
                ms.default_sgd_same_hardware_finish,
                ms.sgd_same_frame_color,
                ms.default_sgd_same_frame_color,
                ms.sgd_same_glass_makeup,
                ms.default_sgd_same_glass_makeup,
                ms.sgd_same_glass_color,
                ms.default_sgd_same_glass_color,
                ms.sgd_same_tempered_glass,
                ms.default_sgd_same_tempered_glass,
                ms.swing_door_same_material,
                ms.default_swing_door_same_material,
                ms.swing_door_same_frame_color,
                ms.default_swing_door_same_frame_color,
                ms.swing_door_same_glass_rating,
                ms.default_swing_door_same_glass_rating,
                ms.swing_door_same_glass_makeup,
                ms.default_swing_door_same_glass_makeup,
                ms.swing_door_same_glass_color,
                ms.default_swing_door_same_glass_color,
                ms.swing_door_same_privacy_glass,
                ms.default_swing_door_same_privacy_glass,
                ms.swing_door_same_hardware_finish,
                ms.default_swing_door_same_hardware_finish,
                ms.swing_door_same_bore_prep,
                ms.default_swing_door_same_bore_prep,
                ms.swing_door_same_prefinish,
                ms.default_swing_door_same_prefinish,
                ms.swing_door_same_tempered_glass,
                ms.default_swing_door_same_tempered_glass,
                ms.spec_door_same_material,
                ms.default_spec_door_same_material,
                ms.spec_door_same_frame_color,
                ms.default_spec_door_same_frame_color,
                ms.spec_door_same_glass_rating,
                ms.default_spec_door_same_glass_rating,
                ms.spec_door_same_glass_makeup,
                ms.default_spec_door_same_glass_makeup,
                ms.spec_door_same_glass_color,
                ms.default_spec_door_same_glass_color,
                ms.spec_door_same_privacy_glass,
                ms.default_spec_door_same_privacy_glass,
                ms.spec_door_same_hardware_finish,
                ms.default_spec_door_same_hardware_finish,
                ms.spec_door_same_bore_prep,
                ms.default_spec_door_same_bore_prep,
                ms.spec_door_same_prefinish,
                ms.default_spec_door_same_prefinish,
                ms.spec_door_same_tempered_glass,
                ms.default_spec_door_same_tempered_glass
            FROM measure_sheets ms
            WHERE ms.measure_sheet_id = :measure_id OR ms.project_number = :measure_id
            """
        
        def map_measure_sheet_row(row):
            if include_customer_data:
                return {
                    'measure_sheet_id': row[0],
                    'branch': row[1],
                    'project_number': row[2],
                    'version': row[3],
                    'measure_status': row[4],
                    'final_measure_status': row[5],
                    'created_at': row[6],
                    'created_by': row[7],
                    'general_notes': row[8],
                    'final_notes': row[9],
                    'manufacturers': json.loads(row[10]) if row[10] else [],
                    'lift_scaffold': bool(row[11]) if row[11] is not None else False,
                    'pool_screen': bool(row[12]) if row[12] is not None else False,
                    'roof_access': bool(row[13]) if row[13] is not None else False,
                    'finance': bool(row[14]) if row[14] is not None else False,
                    'includes_windows': bool(row[15]),
                    'includes_sgd': bool(row[16]),
                    'includes_swing_door': bool(row[17]),
                    'includes_spec_door': bool(row[18]),
                    'window_same_material': bool(row[19]),
                    'default_window_same_material': row[20],
                    'window_same_glass_rating': bool(row[21]),
                    'default_window_same_glass_rating': row[22],
                    'window_same_frame_color': bool(row[23]),
                    'default_window_same_frame_color': row[24],
                    'window_same_install_method': bool(row[25]),
                    'default_window_same_install_method': row[26],
                    'window_same_glass_makeup': bool(row[27]),
                    'default_window_same_glass_makeup': row[28],
                    'window_same_glass_color': bool(row[29]),
                    'default_window_same_glass_color': row[30],
                    'window_same_privacy_glass': bool(row[31]),
                    'default_window_same_privacy_glass': row[32],
                    'window_same_tempered_glass': bool(row[33]),
                    'default_window_same_tempered_glass': row[34],
                    'sgd_same_material': bool(row[35]),
                    'default_sgd_same_material': row[36],
                    'sgd_same_glass_rating': bool(row[37]),
                    'default_sgd_same_glass_rating': row[38],
                    'sgd_same_hardware_finish': bool(row[39]),
                    'default_sgd_same_hardware_finish': row[40],
                    'sgd_same_frame_color': bool(row[41]),
                    'default_sgd_same_frame_color': row[42],
                    'sgd_same_glass_makeup': bool(row[43]),
                    'default_sgd_same_glass_makeup': row[44],
                    'sgd_same_glass_color': bool(row[45]),
                    'default_sgd_same_glass_color': row[46],
                    'sgd_same_tempered_glass': bool(row[47]),
                    'default_sgd_same_tempered_glass': row[48],
                    # Swing Door defaults (10 pairs = 20 columns)
                    'swing_door_same_material': bool(row[49]),
                    'default_swing_door_same_material': row[50],
                    'swing_door_same_frame_color': bool(row[51]),
                    'default_swing_door_same_frame_color': row[52],
                    'swing_door_same_glass_rating': bool(row[53]),
                    'default_swing_door_same_glass_rating': row[54],
                    'swing_door_same_glass_makeup': bool(row[55]),
                    'default_swing_door_same_glass_makeup': row[56],
                    'swing_door_same_glass_color': bool(row[57]),
                    'default_swing_door_same_glass_color': row[58],
                    'swing_door_same_privacy_glass': bool(row[59]),
                    'default_swing_door_same_privacy_glass': row[60],
                    'swing_door_same_hardware_finish': bool(row[61]),
                    'default_swing_door_same_hardware_finish': row[62],
                    'swing_door_same_bore_prep': bool(row[63]),
                    'default_swing_door_same_bore_prep': row[64],
                    'swing_door_same_prefinish': bool(row[65]),
                    'default_swing_door_same_prefinish': row[66],
                    'swing_door_same_tempered_glass': bool(row[67]),
                    'default_swing_door_same_tempered_glass': row[68],
                    # Specialty Door defaults (10 pairs = 20 columns)
                    'spec_door_same_material': bool(row[69]),
                    'default_spec_door_same_material': row[70],
                    'spec_door_same_frame_color': bool(row[71]),
                    'default_spec_door_same_frame_color': row[72],
                    'spec_door_same_glass_rating': bool(row[73]),
                    'default_spec_door_same_glass_rating': row[74],
                    'spec_door_same_glass_makeup': bool(row[75]),
                    'default_spec_door_same_glass_makeup': row[76],
                    'spec_door_same_glass_color': bool(row[77]),
                    'default_spec_door_same_glass_color': row[78],
                    'spec_door_same_privacy_glass': bool(row[79]),
                    'default_spec_door_same_privacy_glass': row[80],
                    'spec_door_same_hardware_finish': bool(row[81]),
                    'default_spec_door_same_hardware_finish': row[82],
                    'spec_door_same_bore_prep': bool(row[83]),
                    'default_spec_door_same_bore_prep': row[84],
                    'spec_door_same_prefinish': bool(row[85]),
                    'default_spec_door_same_prefinish': row[86],
                    'spec_door_same_tempered_glass': bool(row[87]),
                    'default_spec_door_same_tempered_glass': row[88],
                    # Customer info
                    'customer_first_name': row[89],
                    'customer_last_name': row[90],
                    'customer_email': row[91],
                    'customer_phone': row[92],
                    # Property fields
                    'property_nickname': row[93],
                    'property_address': row[94],
                    'property_address2': row[95],
                    'property_city': row[96],
                    'property_state': row[97],
                    'property_zip': row[98],
                    'property_country': row[99],
                    'customer_name': f"{row[89]} {row[90]}",
                    'full_address': f"{row[94]}, {row[96]}, {row[97]} {row[98]}"
                }
            else:
                return {
                    'measure_sheet_id': row[0],
                    'branch': row[1],
                    'project_number': row[2],
                    'version': row[3],
                    'measure_status': row[4],
                    'final_measure_status': row[5],
                    'created_at': row[6],
                    'created_by': row[7],
                    'general_notes': row[8],
                    'final_notes': row[9],
                    'manufacturers': json.loads(row[10]) if row[10] else [],
                    'lift_scaffold': bool(row[11]) if row[11] is not None else False,
                    'pool_screen': bool(row[12]) if row[12] is not None else False,
                    'roof_access': bool(row[13]) if row[13] is not None else False,
                    'finance': bool(row[14]) if row[14] is not None else False,
                    'includes_windows': bool(row[15]),
                    'includes_sgd': bool(row[16]),
                    'includes_swing_door': bool(row[17]),
                    'includes_spec_door': bool(row[18]),
                    'window_same_material': bool(row[19]),
                    'default_window_same_material': row[20],
                    'window_same_glass_rating': bool(row[21]),
                    'default_window_same_glass_rating': row[22],
                    'window_same_frame_color': bool(row[23]),
                    'default_window_same_frame_color': row[24],
                    'window_same_install_method': bool(row[25]),
                    'default_window_same_install_method': row[26],
                    'sgd_same_material': bool(row[27]),
                    'default_sgd_same_material': row[28],
                    'sgd_same_glass_rating': bool(row[29]),
                    'default_sgd_same_glass_rating': row[30],
                    'sgd_same_hardware_finish': bool(row[31]),
                    'default_sgd_same_hardware_finish': row[32],
                    'sgd_same_frame_color': bool(row[33]),
                    'default_sgd_same_frame_color': row[34],
                    # Swing Door defaults (9 fields)
                    'swing_door_same_material': 'Yes' if row[35] == 1 else 'No',
                    'default_swing_door_same_material': row[36],
                    'swing_door_same_frame_color': 'Yes' if row[37] == 1 else 'No',
                    'default_swing_door_same_frame_color': row[38],
                    'swing_door_same_glass_rating': 'Yes' if row[39] == 1 else 'No',
                    'default_swing_door_same_glass_rating': row[40],
                    'swing_door_same_glass_makeup': 'Yes' if row[41] == 1 else 'No',
                    'default_swing_door_same_glass_makeup': row[42],
                    'swing_door_same_glass_color': 'Yes' if row[43] == 1 else 'No',
                    'default_swing_door_same_glass_color': row[44],
                    'swing_door_same_privacy_glass': 'Yes' if row[45] == 1 else 'No',
                    'default_swing_door_same_privacy_glass': row[46],
                    'swing_door_same_hardware_finish': 'Yes' if row[47] == 1 else 'No',
                    'default_swing_door_same_hardware_finish': row[48],
                    'swing_door_same_bore_prep': 'Yes' if row[49] == 1 else 'No',
                    'default_swing_door_same_bore_prep': row[50],
                    'swing_door_same_prefinish': 'Yes' if row[51] == 1 else 'No',
                    'default_swing_door_same_prefinish': row[52],
                    # Specialty Door defaults (9 fields)
                    'spec_door_same_material': 'Yes' if row[53] == 1 else 'No',
                    'default_spec_door_same_material': row[54],
                    'spec_door_same_frame_color': 'Yes' if row[55] == 1 else 'No',
                    'default_spec_door_same_frame_color': row[56],
                    'spec_door_same_glass_rating': 'Yes' if row[57] == 1 else 'No',
                    'default_spec_door_same_glass_rating': row[58],
                    'spec_door_same_glass_makeup': 'Yes' if row[59] == 1 else 'No',
                    'default_spec_door_same_glass_makeup': row[60],
                    'spec_door_same_glass_color': 'Yes' if row[61] == 1 else 'No',
                    'default_spec_door_same_glass_color': row[62],
                    'spec_door_same_privacy_glass': 'Yes' if row[63] == 1 else 'No',
                    'default_spec_door_same_privacy_glass': row[64],
                    'spec_door_same_hardware_finish': 'Yes' if row[65] == 1 else 'No',
                    'default_spec_door_same_hardware_finish': row[66],
                    'spec_door_same_bore_prep': 'Yes' if row[67] == 1 else 'No',
                    'default_spec_door_same_bore_prep': row[68],
                    'spec_door_same_prefinish': 'Yes' if row[69] == 1 else 'No',
                    'default_spec_door_same_prefinish': row[70]
                }
        
        return self.execute_search_with_mapping(
            query, 
            {"measure_id": measure_id}, 
            map_measure_sheet_row
        )
    
    def get_all_line_items(self, measure_id: str) -> dict:
        """Get all line items (both Initial and Final) for a measure sheet"""
        query = """
        SELECT
            line_id,
            measure_sheet_id,
            measure_type,
            line_item_number,
            product_type,
            room,
            floor,
            quantity,
            unit_type,
            size_code,
            width_initial,
            height_initial,
            leg_height_initial,
            width_final,
            height_final,
            leg_height_final,
            material_type,
            frame_color,
            glass_make_up,
            glass_rating,
            glass_color,
            privacy_glass,
            grid_type,
            grid_vertical_qty,
            grid_horizontal_qty,
            hardware_finish,
            door_finish,
            bore_prep,
            rough_width,
            rough_height,
            int_trim,
            int_casing_pattern,
            ext_trim,
            ext_casing_pattern,
            drywall,
            stucco,
            buck,
            oriel_sash,
            wocd,
            mulled,
            cutdown_height,
            fin_flange,
            pool_screen,
            lift_scaffold,
            roof_access,
            product_mfg,
            notes,
            cutdown_required,
            swing_handing,
            spec_door_decorative_glass,
            track_depth,
            frame_depth
        FROM measure_lines
        WHERE measure_sheet_id = :measure_id
        ORDER BY line_item_number, measure_type
        """
        
        def map_line_item_row(row):
            # Infer product_type from unit_type if product_type is None
            unit_type = row[8]  # unit_type is at index 8
            product_type = row[4]  # product_type is at index 4
            
            if product_type is None and unit_type:
                # Infer product type from unit_type
                if unit_type in ['SH', 'DH', 'CA', 'AW', 'PW', 'HR-XO', 'HR-OX', 'HR-XOX', 'CA2', 'AW2', 'Double Hung', 'Single Hung', 'Casement', 'Awning', 'Picture']:
                    product_type = 'Windows'
                elif unit_type in ['SGD', 'Sliding Glass Door']:
                    product_type = 'Sliding Glass Door'
                elif unit_type in ['SD', 'Swing Door']:
                    product_type = 'Swing Door'
                else:
                    product_type = 'Windows'  # Default to Windows if unknown
            
            return {
                'line_id': row[0],
                'line_item_number': row[3],
                'product_type': product_type,
                'room': row[5],
                'floor': row[6],
                'quantity': row[7],
                'size_code': row[9],
                'width_initial': row[10],  # width_initial
                'height_initial': row[11],  # height_initial
                'rough_width': row[28],
                'rough_height': row[29],
                'leg_height_initial': row[12],
                'cutdown_required': row[47],
                'cutdown_height': row[40],
                'unit_type': row[8],
                'material_type': row[16],
                'frame_color': row[17],
                'glass_make_up': row[18],
                'glass_rating': row[19],
                'glass_color': row[20],
                'privacy_glass': row[21],
                'grid_type': row[22],
                'grid_vertical_qty': row[23],
                'grid_horizontal_qty': row[24],
                'hardware_finish': row[25],
                'door_finish': row[26],
                'bore_prep': row[27],
                'wocd': row[38],
                'mulled': row[39],
                'fin_flange': row[41],
                'int_trim': row[30],
                'int_casing_pattern': row[31],
                'ext_trim': row[32],
                'ext_casing_pattern': row[33],
                'drywall': row[34],
                'stucco': row[35],
                'buck': row[36],
                'oriel_sash': row[37],
                'lift_scaffold': row[43],
                'pool_screen': row[42],
                'roof_access': row[44],
                'product_mfg': row[45],
                'swing_handing': row[48],
                'decorative_glass': row[49],
                'notes': row[46],  # notes for initial measures
                'measure_type': row[2],
                'final_width': row[13],  # width_final
                'final_height': row[14],  # height_final
                'leg_height_final': row[15],  # leg_height_final
                'final_notes': row[46],  # notes (same as notes for now)
                'track_depth': row[50],  # track_depth
                'frame_depth': row[51]  # frame_depth
            }
        
        try:
            with self.db_manager.get_session() as session:
                connection = session.connection()
                result = connection.execute(text(query), {"measure_id": measure_id})
                rows = result.fetchall()
                
                line_items = [map_line_item_row(row) for row in rows]
                
                return {
                    "success": True,
                    "data": line_items,
                    "count": len(line_items)
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "data": [],
                "count": 0
            }

    def get_initial_line_items(self, measure_id: str) -> dict:
        """Get line items for initial measures (measure_type = 'Initial')"""
        # Convert project number (P-XXXXX) to numeric measure_sheet_id if needed
        actual_measure_id = measure_id
        if isinstance(measure_id, str) and measure_id.startswith('P-'):
            # Look up numeric ID from project number
            with self.db_manager.get_session() as session:
                connection = session.connection()
                lookup_query = text("SELECT measure_sheet_id FROM measure_sheets WHERE project_number = :project_number LIMIT 1")
                result = connection.execute(lookup_query, {"project_number": measure_id}).fetchone()
                if result:
                    actual_measure_id = str(result[0])
        
        query = """
        SELECT 
            line_id,
            line_item_number,
            product_type,
            room,
            floor,
            quantity,
            size_code,
            width_initial,
            height_initial,
            rough_width,
            rough_height,
            leg_height_initial,
            cutdown_required,
            cutdown_height,
            unit_type,
            material_type,
            frame_color,
            glass_make_up,
            glass_rating,
            glass_color,
            privacy_glass,
            grid_type,
            grid_vertical_qty,
            grid_horizontal_qty,
            hardware_finish,
            door_finish,
            bore_prep,
            wocd,
            mulled,
            fin_flange,
            int_trim,
            int_casing_pattern,
            ext_trim,
            ext_casing_pattern,
            drywall,
            stucco,
            lift_scaffold,
            pool_screen,
            roof_access,
            product_mfg,
            swing_handing,
            spec_door_decorative_glass,
            frame_depth,
            track_depth,
            oriel_sash,
            notes
        FROM measure_lines 
        WHERE measure_sheet_id = :measure_id 
        AND measure_type = 'Initial'
        ORDER BY line_item_number
        """
        
        def map_line_item_row(row):
            # Infer product_type from unit_type if product_type is None
            unit_type = row[14]  # unit_type is at index 14
            product_type = row[2]  # product_type is at index 2
            
            if product_type is None and unit_type:
                # Infer product type from unit_type
                if unit_type in ['SH', 'DH', 'CA', 'AW', 'PW', 'HR-XO', 'HR-OX', 'HR-XOX', 'CA2', 'AW2', 'Double Hung', 'Single Hung', 'Casement', 'Awning', 'Picture']:
                    product_type = 'Windows'
                elif unit_type in ['SGD', 'Sliding Glass Door']:
                    product_type = 'Sliding Glass Door'
                elif unit_type in ['SD', 'Swing Door']:
                    product_type = 'Swing Door'
                else:
                    product_type = 'Windows'  # Default to Windows if unknown
            
            return {
                'line_id': row[0],
                'line_item_number': row[1],
                'product_type': product_type,
                'room': row[3],
                'floor': row[4],
                'quantity': row[5],
                'size_code': row[6],
                'width_initial': row[7],
                'height_initial': row[8],
                'rough_width': row[9],
                'rough_height': row[10],
                'leg_height_initial': row[11],
                'cutdown_required': row[12],
                'cutdown_height': row[13],
                'unit_type': row[14],
                'material_type': row[15],
                'frame_color': row[16],
                'glass_make_up': row[17],
                'glass_rating': row[18],
                'glass_color': row[19],
                'privacy_glass': row[20],
                'grid_type': row[21],
                'grid_vertical_qty': row[22],
                'grid_horizontal_qty': row[23],
                'hardware_finish': row[24],
                'door_finish': row[25],
                'bore_prep': row[26],
                'wocd': row[27],
                'mulled': row[28],
                'fin_flange': row[29],
                'int_trim': row[30],
                'int_casing_pattern': row[31],
                'ext_trim': row[32],
                'ext_casing_pattern': row[33],
                'drywall': row[34],
                'stucco': row[35],
                'lift_scaffold': row[36],
                'pool_screen': row[37],
                'roof_access': row[38],
                'manufacturer': row[39],  # Map product_mfg to manufacturer for frontend compatibility
                'swing_handing': row[40],
                'decorative_glass': row[41],
                'frame_depth': row[42],
                'track_depth': row[43],
                'oriel_sash': row[44],
                'notes': row[45],
                'measure_type': 'Initial'  # Explicitly set since query filters for Initial
            }
        
        return self.execute_search_with_mapping(
            query, 
            {"measure_id": actual_measure_id}, 
            map_line_item_row
        )
    
    def search_by_customer(self, customer_name: str, limit: int = 50) -> dict:
        """Search measure sheets by customer name"""
        query = """
        SELECT
            ms.measure_sheet_id,
            ms.branch,
            ms.measure_status,
            ms.created_at,
            ms.created_by,
            ms.general_notes,
            ms.manufacturers,
            c.first_name,
            c.last_name,
            c.email,
            c.primary_phone,
            c.address,
            c.city,
            c.state,
            c.zip
        FROM measure_sheets ms
        JOIN customers c ON ms.customer_id = c.customer_id
        WHERE (c.first_name LIKE :customer_name OR c.last_name LIKE :customer_name)
        ORDER BY ms.created_at DESC
        LIMIT :limit
        """

        def map_measure_sheet_row(row):
            return {
                'measure_sheet_id': row[0],
                'branch': row[1],
                'measure_status': row[2],
                'created_at': row[3],
                'created_by': row[4],
                'general_notes': row[5],
                'manufacturers': row[6],
                'customer_first_name': row[7],
                'customer_last_name': row[8],
                'customer_email': row[9],
                'customer_phone': row[10],
                'customer_address': row[11],
                'customer_city': row[12],
                'customer_state': row[13],
                'customer_zip': row[14],
                'customer_name': f"{row[7]} {row[8]}",
                'full_address': f"{row[11]}, {row[12]}, {row[13]} {row[14]}"
            }
        
        return self.execute_search_with_mapping(
            query, 
            {"customer_name": f"%{customer_name}%", "limit": limit}, 
            map_measure_sheet_row
        )
    
    def search_by_status(self, status: str, limit: int = 50) -> dict:
        """Search measure sheets by status"""
        query = """
        SELECT
            ms.measure_sheet_id,
            ms.branch,
            ms.measure_status,
            ms.created_at,
            ms.created_by,
            ms.general_notes,
            ms.manufacturers,
            c.first_name,
            c.last_name,
            c.email,
            c.primary_phone,
            c.address,
            c.city,
            c.state,
            c.zip
        FROM measure_sheets ms
        JOIN customers c ON ms.customer_id = c.customer_id
        WHERE ms.measure_status = :status
        ORDER BY ms.created_at DESC
        LIMIT :limit
        """

        def map_measure_sheet_row(row):
            return {
                'measure_sheet_id': row[0],
                'branch': row[1],
                'measure_status': row[2],
                'created_at': row[3],
                'created_by': row[4],
                'general_notes': row[5],
                'manufacturers': row[6],
                'customer_first_name': row[7],
                'customer_last_name': row[8],
                'customer_email': row[9],
                'customer_phone': row[10],
                'customer_address': row[11],
                'customer_city': row[12],
                'customer_state': row[13],
                'customer_zip': row[14],
                'customer_name': f"{row[7]} {row[8]}",
                'full_address': f"{row[11]}, {row[12]}, {row[13]} {row[14]}"
            }
        
        return self.execute_search_with_mapping(
            query, 
            {"status": status, "limit": limit}, 
            map_measure_sheet_row
        )
    
    def search_all(self, limit: int = 50, offset: int = 0) -> dict:
        """Get all measure sheets with pagination"""
        query = """
        SELECT
            ms.measure_sheet_id,
            ms.branch,
            ms.measure_status,
            ms.created_at,
            ms.created_by,
            ms.general_notes,
            ms.manufacturers,
            c.first_name,
            c.last_name,
            c.email,
            c.primary_phone,
            c.address,
            c.city,
            c.state,
            c.zip
        FROM measure_sheets ms
        JOIN customers c ON ms.customer_id = c.customer_id
        ORDER BY ms.created_at DESC
        LIMIT :limit OFFSET :offset
        """

        def map_measure_sheet_row(row):
            return {
                'measure_sheet_id': row[0],
                'branch': row[1],
                'measure_status': row[2],
                'created_at': row[3],
                'created_by': row[4],
                'general_notes': row[5],
                'manufacturers': row[6],
                'customer_first_name': row[7],
                'customer_last_name': row[8],
                'customer_email': row[9],
                'customer_phone': row[10],
                'customer_address': row[11],
                'customer_city': row[12],
                'customer_state': row[13],
                'customer_zip': row[14],
                'customer_name': f"{row[7]} {row[8]}",
                'full_address': f"{row[11]}, {row[12]}, {row[13]} {row[14]}"
            }
        
        return self.execute_search_with_mapping(
            query, 
            {"limit": limit, "offset": offset}, 
            map_measure_sheet_row
        )
