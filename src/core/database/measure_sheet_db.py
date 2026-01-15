"""
Database operations for Measure Sheet feature
Handles customer data, measure sheets, and measure lines
"""

from sqlalchemy import text
from typing import List, Dict, Optional, Tuple
import logging
from .db import db_manager
import json

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MeasureSheetDB:
    """Database operations for Measure Sheet feature"""
    
    def __init__(self):
        self.engine = db_manager.get_engine()
        
    def test_connection(self) -> bool:
        """Test database connection"""
        return db_manager.test_connection()
    
    def get_measure_sheet_by_id(self, measure_id: str) -> Optional[Dict]:
        """Get measure sheet details by ID"""
        print("="*80)
        print(f"🚨 get_measure_sheet_by_id CALLED with measure_id: {measure_id} (type: {type(measure_id)})")
        print("="*80)
        try:
            measure_id_str = str(measure_id).strip() if measure_id else None
            if not measure_id_str:
                print(f"❌ get_measure_sheet_by_id: Empty measure_id provided")
                return None
                
            print(f"🔍 get_measure_sheet_by_id: Looking for measure_id: '{measure_id_str}' (type: {type(measure_id)})")
            
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # First, check if measure sheet exists (without JOIN to avoid JOIN issues)
                check_query = text("""
                    SELECT measure_sheet_id, project_number, customer_id 
                    FROM measure_sheets 
                    WHERE CAST(measure_sheet_id AS CHAR) = :measure_id 
                       OR project_number = :measure_id
                    LIMIT 1
                """)
                
                try:
                    check_result = connection.execute(check_query, {"measure_id": measure_id_str}).fetchone()
                    print(f"🔍 get_measure_sheet_by_id: Check query result: {check_result}")
                except Exception as e:
                    print(f"❌ get_measure_sheet_by_id: Error in check query: {e}")
                    import traceback
                    traceback.print_exc()
                    return None
                
                if not check_result:
                    print(f"❌ get_measure_sheet_by_id: Measure sheet not found in database for: {measure_id_str}")
                    return None
                
                # If found, get full details with JOIN
                query = text("""
                SELECT
                    ms.measure_sheet_id,
                    ms.branch,
                    ms.project_number,
                    ms.version,
                    ms.customer_id,
                    ms.created_at,
                    ms.measure_status,
                    ms.final_measure_status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
                    CONCAT(c.address, ', ', c.city, ', ', c.state, ' ', c.zip) as full_address,
                    c.primary_phone,
                    c.email,
                    ms.general_notes,
                    ms.manufacturers,
                    ms.lift_scaffold,
                    ms.pool_screen,
                    ms.roof_access,
                    ms.finance,
                    ms.includes_windows,
                    ms.includes_sgd,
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
                    ms.includes_swing_door,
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
                    ms.swing_door_same_prefinish,
                    ms.default_swing_door_same_prefinish,
                    ms.swing_door_same_hardware_finish,
                    ms.default_swing_door_same_hardware_finish,
                    ms.swing_door_same_bore_prep,
                    ms.default_swing_door_same_bore_prep,
                    ms.swing_door_same_tempered_glass,
                    ms.default_swing_door_same_tempered_glass,
                    ms.includes_spec_door,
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
                    ms.spec_door_same_prefinish,
                    ms.default_spec_door_same_prefinish,
                    ms.spec_door_same_hardware_finish,
                    ms.default_spec_door_same_hardware_finish,
                    ms.spec_door_same_bore_prep,
                    ms.default_spec_door_same_bore_prep,
                    ms.spec_door_same_tempered_glass,
                    ms.default_spec_door_same_tempered_glass,
                    ms.final_notes
                FROM measure_sheets ms
                LEFT JOIN customers c ON ms.customer_id = c.customer_id
                WHERE CAST(ms.measure_sheet_id AS CHAR) = :measure_id 
                   OR ms.project_number = :measure_id
                LIMIT 1
                """)
                
                result = connection.execute(query, {"measure_id": measure_id_str}).fetchone()
                print(f"🔍 get_measure_sheet_by_id: Full query result: {result is not None}")
                if result:
                    print(f"🔍 get_measure_sheet_by_id: Service options from DB:")
                    print(f"   lift_scaffold: {result[14]} (type: {type(result[14])})")
                    print(f"   pool_screen: {result[15]} (type: {type(result[15])})")
                    print(f"   roof_access: {result[16]} (type: {type(result[16])})")
                    print(f"   finance: {result[17]} (type: {type(result[17])})")
                
                if not result:
                    return None
                    
                # Convert boolean values back to readable strings
                includes_windows = 'Yes' if result[18] == 1 else 'No' if result[18] == 0 else 'Yes'
                includes_sgd = 'Yes' if result[19] == 1 else 'No' if result[19] == 0 else 'Yes'
                includes_swing_door = 'Yes' if result[50] == 1 else 'No' if result[50] == 0 else 'Yes'
                includes_spec_door = 'Yes' if result[71] == 1 else 'No' if result[71] == 0 else 'Yes'

                measure_sheet = {
                    'measure_sheet_id': result[0],
                    'branch': result[1],
                    'project_number': result[2],
                    'version': result[3],
                    'customer_id': result[4],
                    'created_at': result[5],
                    'measure_status': result[6],
                    'final_measure_status': result[7],
                    'customer_name': result[8],
                    'address': result[9],
                    'phone': result[10],
                    'email': result[11],
                    # Project specifications from database
                    'general_notes': result[12] or '',
                    'manufacturers': json.loads(result[13]) if result[13] else [],
                    'lift_scaffold': bool(result[14]) if result[14] is not None else False,
                    'pool_screen': bool(result[15]) if result[15] is not None else False,
                    'roof_access': bool(result[16]) if result[16] is not None else False,
                    'finance': bool(result[17]) if result[17] is not None else False,
                    'includes_windows': includes_windows,
                    'includes_sgd': includes_sgd,
                    'includes_swing_door': includes_swing_door,
                    'includes_spec_door': includes_spec_door,
                    # Window defaults
                    'window_same_material': result[20] or False,
                    'default_window_same_material': result[21] or '',
                    'window_same_glass_rating': result[22] or False,
                    'default_window_same_glass_rating': result[23] or '',
                    'window_same_frame_color': result[24] or False,
                    'default_window_same_frame_color': result[25] or '',
                    'window_same_install_method': result[26] or False,
                    'default_window_same_install_method': result[27] or '',
                    'window_same_glass_makeup': result[28] or False,
                    'default_window_same_glass_makeup': result[29] or '',
                    'window_same_glass_color': result[30] or False,
                    'default_window_same_glass_color': result[31] or '',
                    'window_same_privacy_glass': result[32] or False,
                    'default_window_same_privacy_glass': result[33] or '',
                    'window_same_tempered_glass': result[34] or False,
                    'default_window_same_tempered_glass': result[35] or '',
                    # Sliding Glass Door defaults
                    'sgd_same_material': result[36] or False,
                    'default_sgd_same_material': result[37] or '',
                    'sgd_same_glass_rating': result[38] or False,
                    'default_sgd_same_glass_rating': result[39] or '',
                    'sgd_same_hardware_finish': result[40] or False,
                    'default_sgd_same_hardware_finish': result[41] or '',
                    'sgd_same_frame_color': result[42] or False,
                    'default_sgd_same_frame_color': result[43] or '',
                    'sgd_same_glass_makeup': result[44] or False,
                    'default_sgd_same_glass_makeup': result[45] or '',
                    'sgd_same_glass_color': result[46] or False,
                    'default_sgd_same_glass_color': result[47] or '',
                    'sgd_same_tempered_glass': result[48] or False,
                    'default_sgd_same_tempered_glass': result[49] or '',
                    # Swing Door defaults
                    'swing_door_same_material': result[51] or False,
                    'default_swing_door_same_material': result[52] or '',
                    'swing_door_same_frame_color': result[53] or False,
                    'default_swing_door_same_frame_color': result[54] or '',
                    'swing_door_same_glass_rating': result[55] or False,
                    'default_swing_door_same_glass_rating': result[56] or '',
                    'swing_door_same_glass_makeup': result[57] or False,
                    'default_swing_door_same_glass_makeup': result[58] or '',
                    'swing_door_same_glass_color': result[59] or False,
                    'default_swing_door_same_glass_color': result[60] or '',
                    'swing_door_same_privacy_glass': result[61] or False,
                    'default_swing_door_same_privacy_glass': result[62] or '',
                    'swing_door_same_prefinish': result[63] or False,
                    'default_swing_door_same_prefinish': result[64] or '',
                    'swing_door_same_hardware_finish': result[65] or False,
                    'default_swing_door_same_hardware_finish': result[66] or '',
                    'swing_door_same_bore_prep': result[67] or False,
                    'default_swing_door_same_bore_prep': result[68] or '',
                    'swing_door_same_tempered_glass': result[69] or False,
                    'default_swing_door_same_tempered_glass': result[70] or '',
                    # Specialty Door defaults
                    'spec_door_same_material': result[72] or False,
                    'default_spec_door_same_material': result[73] or '',
                    'spec_door_same_frame_color': result[74] or False,
                    'default_spec_door_same_frame_color': result[75] or '',
                    'spec_door_same_glass_rating': result[76] or False,
                    'default_spec_door_same_glass_rating': result[77] or '',
                    'spec_door_same_glass_makeup': result[78] or False,
                    'default_spec_door_same_glass_makeup': result[79] or '',
                    'spec_door_same_glass_color': result[80] or False,
                    'default_spec_door_same_glass_color': result[81] or '',
                    'spec_door_same_privacy_glass': result[82] or False,
                    'default_spec_door_same_privacy_glass': result[83] or '',
                    'spec_door_same_prefinish': result[84] or False,
                    'default_spec_door_same_prefinish': result[85] or '',
                    'spec_door_same_hardware_finish': result[86] or False,
                    'default_spec_door_same_hardware_finish': result[87] or '',
                    'spec_door_same_bore_prep': result[88] or False,
                    'default_spec_door_same_bore_prep': result[89] or '',
                    'spec_door_same_tempered_glass': result[90] or False,
                    'default_spec_door_same_tempered_glass': result[91] or '',
                    'final_notes': result[92] or ''
                }
                
                # Get measure lines
                lines_query = text("""
                SELECT 
                    ml.line_id,
                    ml.line_item_number,
                    ml.room,
                    ml.product_type,
                    ml.width_initial,
                    ml.height_initial,
                    ml.quantity,
                    ml.notes,
                    ml.width_final,
                    ml.height_final,
                    ml.quantity,
                    ml.notes,
                    ml.measure_type,
                    CASE WHEN ml.width_final IS NOT NULL AND ml.height_final IS NOT NULL THEN 1 ELSE 0 END as is_final_complete
                FROM measure_lines ml
                WHERE ml.measure_sheet_id = :measure_id
                ORDER BY ml.line_item_number, ml.measure_type
                """)
                
                lines = connection.execute(lines_query, {"measure_id": measure_id}).fetchall()
                
                measure_sheet['lines'] = []
                for line in lines:
                    measure_sheet['lines'].append({
                        'line_id': line[0],
                        'line_item_number': line[1],
                        'room': line[2],
                        'window_type': line[3],
                        'width_initial': line[4],
                        'height_initial': line[5],
                        'initial_quantity': line[6],
                        'initial_notes': line[7],
                        'final_width': line[8],
                        'final_height': line[9],
                        'final_quantity': line[10],
                        'final_notes': line[11],
                        'measure_type': line[12],
                        'is_final_complete': line[13]
                    })
                
                return measure_sheet
                
        except Exception as e:
            print(f"❌❌❌ EXCEPTION in get_measure_sheet_by_id: {str(e)}")
            import traceback
            traceback.print_exc()
            logger.error(f"Error getting measure sheet: {str(e)}")
            return None
    
    def get_all_measure_sheets(self) -> List[Dict]:
        """Get all measure sheets with basic info"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                query = text("""
                                SELECT
                    ms.measure_sheet_id,
                    ms.customer_id,
                    ms.created_at,
                    ms.measure_status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name,
                    CONCAT(c.address, ', ', c.city, ', ', c.state, ' ', c.zip) as full_address
                FROM measure_sheets ms
                JOIN customers c ON ms.customer_id = c.customer_id
                ORDER BY ms.created_at DESC
                """)
                
                results = connection.execute(query).fetchall()
                
                measure_sheets = []
                for row in results:
                    measure_sheets.append({
                        'measure_sheet_id': row[0],
                        'customer_id': row[1],
                        'created_at': row[2],
                        'measure_status': row[3],
                        'customer_first_name': row[4].split(' ')[0] if row[4] else None,
                        'customer_last_name': ' '.join(row[4].split(' ')[1:]) if row[4] and len(row[4].split(' ')) > 1 else None,
                        'customer_email': None,  # Not selected in this query
                        'address': row[5]
                    })
                
                return measure_sheets
                
        except Exception as e:
            logger.error(f"Error getting measure sheets: {str(e)}")
            return []
    
    def update_final_measurements(self, measure_id: str, line_id: int, 
                                final_width: float, final_height: float, 
                                final_quantity: int, final_notes: str) -> bool:
        """Update final measurements for a specific line"""
        try:
            print(f"🔍 Updating line {line_id} with data: width={final_width}, height={final_height}, qty={final_quantity}, notes='{final_notes}'")
            
            with db_manager.get_session() as session:
                connection = session.connection()
                query = text("""
                UPDATE measure_lines 
                SET 
                    width_final = :final_width,
                    height_final = :final_height,
                    quantity = :final_quantity,
                    notes = :final_notes
                WHERE measure_sheet_id = :measure_id AND line_id = :line_id
                """)
                
                params = {
                    "final_width": final_width,
                    "final_height": final_height,
                    "final_quantity": final_quantity,
                    "final_notes": final_notes,
                    "measure_id": measure_id,
                    "line_id": line_id
                }
                print(f"📝 Executing query with params: {params}")
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                print(f"📊 Rows affected: {rows_affected}")
                
                if rows_affected == 0:
                    print(f"⚠️ No rows were updated for line {line_id}")
                    # Let's check if the line exists
                    check_query = text("SELECT line_id FROM measure_lines WHERE measure_sheet_id = :measure_id AND line_id = :line_id")
                    result = connection.execute(check_query, {"measure_id": measure_id, "line_id": line_id}).fetchone()
                    if not result:
                        print(f"❌ Line {line_id} does not exist in measure sheet {measure_id}")
                    else:
                        print(f"✅ Line {line_id} exists but no update occurred")
                
                success = rows_affected > 0
                print(f"✅ Update {'successful' if success else 'failed'} for line {line_id}")
                return success
                
        except Exception as e:
            print(f"❌ Error updating final measurements: {str(e)}")
            logger.error(f"Error updating final measurements: {str(e)}")
            return False

    def update_final_measurements_batch(self, measure_id: str, final_measurements: list, is_draft: bool = True, final_notes: str = '') -> dict:
        """Update final measurements for multiple lines in a batch"""
        try:
            print(f"🔍 Updating final measurements for measure sheet {measure_id}")
            print(f"📊 Final measurements data: {final_measurements}")
            print(f"📝 Is draft: {is_draft}")
            
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # First, get the numeric measure_sheet_id from the database
                # measure_id could be a project_number (P-01472) or numeric ID
                print(f"🔍 Looking up measure_sheet_id for: {measure_id} (type: {type(measure_id)})")
                
                id_query = text("""
                    SELECT measure_sheet_id 
                    FROM measure_sheets 
                    WHERE CAST(measure_sheet_id AS CHAR) = :measure_id 
                       OR project_number = :measure_id
                    LIMIT 1
                """)
                
                # Use the measure_id as-is (could be string or numeric)
                id_result = connection.execute(id_query, {"measure_id": str(measure_id)}).fetchone()
                
                if not id_result:
                    print(f"❌ No measure sheet found for: {measure_id}")
                    return {
                        "success": False,
                        "error": f"Measure sheet not found: {measure_id}",
                        "message": f"Could not find measure sheet with ID {measure_id}"
                    }
                
                numeric_measure_sheet_id = int(id_result[0])
                print(f"✅ Found measure_sheet_id: {numeric_measure_sheet_id} for measure_id: {measure_id}")
                
                success_count = 0
                error_count = 0
                errors = []
                
                for measurement in final_measurements:
                    try:
                        line_id = measurement.get('line_id')
                        if not line_id:
                            error_count += 1
                            errors.append(f"Missing line_id in measurement: {measurement}")
                            continue
                        
                        # Update the Final measure line (where measure_type = 'Final')
                        query = text("""
                        UPDATE measure_lines
                        SET
                            width_final = :final_width,
                            height_final = :final_height,
                            leg_height_final = :leg_height_final,
                            track_depth = :track_depth,
                            frame_depth = :frame_depth,
                            stucco = :stucco,
                            buck = :buck,
                            fin_flange = :fin_flange,
                            notes = :final_notes
                        WHERE measure_sheet_id = :measure_sheet_id
                          AND line_id = :line_id
                          AND measure_type = 'Final'
                        """)
                        
                        params = {
                            "final_width": measurement.get('final_width'),
                            "final_height": measurement.get('final_height'),
                            "leg_height_final": measurement.get('final_leg_height') or measurement.get('leg_height_final'),
                            "track_depth": measurement.get('track_depth'),
                            "frame_depth": measurement.get('frame_depth'),
                            "stucco": measurement.get('stucco'),
                            "buck": measurement.get('buck'),
                            "fin_flange": measurement.get('fin_flange'),
                            "final_notes": measurement.get('final_notes'),
                            "measure_sheet_id": numeric_measure_sheet_id,
                            "line_id": line_id
                        }
                        
                        print(f"📝 Updating line {line_id} with params: {params}")
                        
                        result = connection.execute(query, params)
                        rows_affected = result.rowcount
                        
                        if rows_affected > 0:
                            success_count += 1
                            print(f"✅ Successfully updated line {line_id}")
                        else:
                            error_count += 1
                            errors.append(f"No rows updated for line {line_id}")
                            print(f"⚠️ No rows updated for line {line_id}")
                            
                    except Exception as e:
                        error_count += 1
                        error_msg = f"Error updating line {line_id}: {str(e)}"
                        errors.append(error_msg)
                        print(f"❌ {error_msg}")
                
                # Update final notes in measure sheet
                if final_notes:
                    try:
                        notes_query = text("""
                        UPDATE measure_sheets 
                        SET final_notes = :final_notes
                        WHERE measure_sheet_id = :measure_sheet_id
                        """)
                        connection.execute(notes_query, {"final_notes": final_notes, "measure_sheet_id": numeric_measure_sheet_id})
                        print(f"✅ Updated measure sheet {measure_id} final notes")
                    except Exception as e:
                        print(f"⚠️ Error updating measure sheet final notes: {str(e)}")
                
                # Update final measure status if not draft
                if not is_draft:
                    try:
                        final_status_query = text("""
                        UPDATE measure_sheets 
                        SET final_measure_status = 'Completed'
                        WHERE measure_sheet_id = :measure_sheet_id
                        """)
                        connection.execute(final_status_query, {"measure_sheet_id": numeric_measure_sheet_id})
                        print(f"✅ Updated measure sheet {measure_id} final status to Completed")
                    except Exception as e:
                        print(f"⚠️ Error updating final measure status: {str(e)}")
                
                # Commit all changes at the end
                session.commit()
                
                result = {
                    "success": success_count > 0,
                    "success_count": success_count,
                    "error_count": error_count,
                    "total_count": len(final_measurements),
                    "errors": errors
                }
                
                print(f"📊 Batch update result: {result}")
                return result
                
        except Exception as e:
            print(f"❌ Error in batch update: {str(e)}")
            logger.error(f"Error in batch update: {str(e)}")
            return {
                "success": False,
                "success_count": 0,
                "error_count": len(final_measurements),
                "total_count": len(final_measurements),
                "errors": [f"Batch update failed: {str(e)}"]
            }
    
    def create_initial_measure_sheet(self, payload: dict) -> dict:
        """Create a new initial measure sheet with customer and measure lines"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Extract data from payload
                customer_info = payload.get('customer_info', {})
                property_info = payload.get('property_info', {})
                sheet_metadata = payload.get('sheet_metadata', {})
                line_items = payload.get('line_items', [])
                
                # Extract manufacturers from sheet_metadata (for future use)
                manufacturers = sheet_metadata.get('manufacturers', [])
                if not isinstance(manufacturers, list):
                    manufacturers = [manufacturers] if manufacturers else []
                
                # Validate required fields
                validation_errors = self._validate_payload(customer_info, property_info, sheet_metadata, line_items)
                if validation_errors:
                    return {
                        "success": False,
                        "error": "Validation failed",
                        "validation_errors": validation_errors,
                        "message": "Please check the form and try again"
                    }
                
                # Insert customer if not exists
                customer_id = self._get_or_create_customer(connection, customer_info)
                
                # Insert property if not exists
                property_id = self._get_or_create_property(connection, customer_id, property_info)
                
                # Create measure sheet
                measure_sheet_id = self._create_measure_sheet(connection, customer_id, property_id, payload)
                
                # Create measure lines (both Initial and Final)
                for i, line_item in enumerate(line_items, 1):
                    self._create_measure_line(connection, measure_sheet_id, line_item, i)
                
                # Let the session manager handle the commit
                
                logger.info(f"✅ Created initial measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "measure_sheet_id": measure_sheet_id,
                    "customer_id": customer_id,
                    "message": "Initial measure sheet created successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error creating initial measure sheet: {str(e)}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create initial measure sheet"
            }

    def create_draft_measure_sheet(self, payload: dict) -> dict:
        """Create a draft measure sheet with relaxed validation"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Extract data from payload
                customer_info = payload.get('customer_info', {})
                property_info = payload.get('property_info', {})
                sheet_metadata = payload.get('sheet_metadata', {})
                line_items = payload.get('line_items', [])
                
                # Extract manufacturers from sheet_metadata (for future use)
                manufacturers = sheet_metadata.get('manufacturers', [])
                if not isinstance(manufacturers, list):
                    manufacturers = [manufacturers] if manufacturers else []
                
                # Relaxed validation for drafts - only require basic customer info
                if not customer_info.get('first_name') or not customer_info.get('last_name'):
                    return {
                        "success": False,
                        "error": "Customer first and last name are required for draft"
                    }
                
                # Insert customer if not exists
                customer_id = self._get_or_create_customer(connection, customer_info)
                
                # Insert property if not exists
                property_id = self._get_or_create_property(connection, customer_id, property_info)
                
                # Create measure sheet with draft status
                measure_sheet_id = self._create_measure_sheet(connection, customer_id, property_id, payload)
                
                # Create measure lines (if any) - continue on errors for drafts
                line_items_created = 0
                for i, line_item in enumerate(line_items, 1):
                    try:
                        self._create_measure_line(connection, measure_sheet_id, line_item, i)
                        line_items_created += 1
                    except Exception as e:
                        logger.error(f"Error creating line item {i} for draft: {e}")
                        continue
                
                logger.info(f"✅ Created draft measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "measure_sheet_id": measure_sheet_id,
                    "customer_id": customer_id,
                    "line_items_created": line_items_created,
                    "message": f"Draft saved successfully with {line_items_created} line items"
                }
                
        except Exception as e:
            logger.error(f"❌ Error creating draft measure sheet: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to save draft measure sheet"
            }

    def lookup_measure_sheets(self, customer_name: str = None, measure_id: str = None, status: str = None) -> dict:
        """Lookup measure sheets by various criteria"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = """
                    SELECT 
                        ms.measure_sheet_id,
                        ms.measure_status,
                        ms.created_at,
                        ms.created_by,
                        c.first_name,
                        c.last_name,
                        c.email
                    FROM measure_sheets ms
                    JOIN customers c ON ms.customer_id = c.customer_id
                """
                
                conditions = []
                params = {}
                
                if customer_name:
                    conditions.append("(c.first_name LIKE :customer_name OR c.last_name LIKE :customer_name OR ms.created_by LIKE :customer_name)")
                    params['customer_name'] = f"%{customer_name}%"
                
                if measure_id:
                    conditions.append("ms.measure_sheet_id = :measure_id")
                    params['measure_id'] = measure_id
                
                if status:
                    conditions.append("ms.measure_status = :status")
                    params['status'] = status
                
                if conditions:
                    query += " WHERE " + " AND ".join(conditions)
                
                query += " ORDER BY ms.created_at DESC LIMIT 50"
                
                result = connection.execute(text(query), params)
                rows = result.fetchall()
                measure_sheets = []
                for row in rows:
                    measure_sheets.append({
                        'measure_sheet_id': row[0],
                        'measure_status': row[1],
                        'created_at': row[2],
                        'created_by': row[3],
                        'customer_first_name': row[4],
                        'customer_last_name': row[5],
                        'customer_email': row[6]
                    })
                
                return {
                    "success": True,
                    "measure_sheets": measure_sheets,
                    "count": len(measure_sheets)
                }
                
        except Exception as e:
            logger.error(f"❌ Error looking up measure sheets: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to lookup measure sheets"
            }
    
    def count_measures_by_project_number(self, project_number: str) -> int:
        """Count existing measure sheets for a given project number"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = """
                    SELECT COUNT(*) 
                    FROM measure_sheets 
                    WHERE project_number = :project_number
                """
                
                result = connection.execute(text(query), {"project_number": project_number})
                count = result.fetchone()[0]
                
                logger.info(f"📊 Project {project_number} has {count} existing measure sheet(s)")
                return count
                
        except Exception as e:
            logger.error(f"❌ Error counting measures by project number: {str(e)}")
            return 0
    
    def get_measures_by_project_number(self, project_number: str) -> list:
        """Get all measure sheets for a given project number with status and version info"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = """
                    SELECT
                        measure_sheet_id,
                        project_number,
                        version,
                        measure_status,
                        final_measure_status,
                        created_at,
                        created_by
                    FROM measure_sheets
                    WHERE project_number = :project_number
                    ORDER BY version DESC
                """

                result = connection.execute(text(query), {"project_number": project_number})
                rows = result.fetchall()

                measures = []
                for row in rows:
                    measures.append({
                        'measure_sheet_id': row[0],
                        'project_number': row[1],
                        'version': row[2],
                        'measure_status': row[3],
                        'final_measure_status': row[4],
                        'created_at': row[5].strftime('%Y-%m-%d %H:%M:%S') if row[5] else None,
                        'created_by': row[6]
                    })

                logger.info(f"INFO: Found {len(measures)} measure sheet(s) for project {project_number}")
                return measures
                
        except Exception as e:
            logger.error(f"ERROR: Error getting measures by project number: {str(e)}")
            return []

    def get_measure_sheet_for_edit(self, measure_id: str) -> dict:
        """Get measure sheet data for editing"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Get measure sheet and customer info
                sheet_result = connection.execute(text("""
                    SELECT
                        ms.*,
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
                    WHERE ms.measure_sheet_id = :measure_id
                """), {"measure_id": measure_id})
                
                sheet_data = sheet_result.fetchone()
                if not sheet_data:
                    return {
                        "success": False,
                        "error": "Measure sheet not found"
                    }
                
                # Get line items
                line_items_result = connection.execute(text("""
                    SELECT * FROM measure_lines 
                    WHERE measure_sheet_id = :measure_id 
                    ORDER BY line_item_number
                """), {"measure_id": measure_id})
                
                line_items = [dict(row) for row in line_items_result.fetchall()]
                
                # Format data for frontend
                customer_info = {
                    "first_name": sheet_data.first_name,
                    "last_name": sheet_data.last_name,
                    "email": sheet_data.email,
                    "phone": sheet_data.primary_phone,
                    "address": sheet_data.address,
                    "city": sheet_data.city,
                    "state": sheet_data.state,
                    "zip": sheet_data.zip
                }
                
                sheet_metadata = {
                    "created_by": sheet_data.created_by,
                    "measure_status": sheet_data.measure_status,
                    "general_notes": sheet_data.general_notes,
                    "manufacturers": json.loads(sheet_data.manufacturers) if sheet_data.manufacturers else []
                }
                
                return {
                    "success": True,
                    "measure_sheet_id": measure_id,
                    "customer_info": customer_info,
                    "sheet_metadata": sheet_metadata,
                    "line_items": line_items
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting measure sheet for edit: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to get measure sheet for editing"
            }

    def update_measure_sheet(self, measure_id: str, payload: dict) -> dict:
        """Update an existing measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Extract sheet metadata for validation
                sheet_metadata = payload.get('sheet_metadata', {})
                
                # Validate required fields before updating
                if not sheet_metadata.get('created_by') or not sheet_metadata.get('created_by', '').strip():
                    return {
                        "success": False,
                        "error": "Created by is required",
                        "message": "Cannot update measure sheet without 'Created By' field"
                    }
                
                # Update customer info - handle both formats
                customer_info = payload.get('customer_info', {})
                property_info = payload.get('property_info', {})
                
                if not customer_info:
                    # Try direct payload format (frontend format)
                    customer_info = {
                        'first_name': payload.get('customer_first_name', ''),
                        'last_name': payload.get('customer_last_name', ''),
                        'email': payload.get('customer_email', ''),
                        'phone': payload.get('customer_phone', '')
                    }
                
                if not property_info:
                    # Try direct payload format (frontend format)
                    property_info = {
                        'address': payload.get('property_address', ''),
                        'city': payload.get('property_city', ''),
                        'state': payload.get('property_state', ''),
                        'zip': payload.get('property_zip', ''),
                        'nickname': payload.get('property_nickname', '')
                    }
                
                # Only update customer data if we have valid values
                if customer_info.get('first_name') and customer_info.get('last_name'):
                    connection.execute(text("""
                        UPDATE customers c
                        JOIN measure_sheets ms ON c.customer_id = ms.customer_id
                        SET 
                            c.first_name = :first_name,
                            c.last_name = :last_name,
                            c.email = :email,
                            c.primary_phone = :phone
                        WHERE ms.measure_sheet_id = :measure_id
                    """), {
                        "first_name": customer_info.get('first_name', ''),
                        "last_name": customer_info.get('last_name', ''),
                        "email": customer_info.get('email', ''),
                        "phone": customer_info.get('phone', ''),
                        "measure_id": measure_id
                    })
                    
                    # Update property data separately
                    connection.execute(text("""
                        UPDATE properties p
                        JOIN measure_sheets ms ON p.property_id = ms.property_id
                        SET
                            p.address = :address,
                            p.city = :city,
                            p.state = :state,
                            p.zip = :zip
                        WHERE ms.measure_sheet_id = :measure_id
                    """), {
                        "address": property_info.get('address', ''),
                        "city": property_info.get('city', ''),
                        "state": property_info.get('state', ''),
                        "zip": property_info.get('zip', ''),
                        "nickname": property_info.get('nickname', ''),
                        "measure_id": measure_id
                    })
                
                # Update measure sheet metadata (already extracted above for validation)
                manufacturers = sheet_metadata.get('manufacturers', [])
                manufacturers_json = json.dumps(manufacturers) if manufacturers else None
                
                # Get measure_status from payload, default to 'Draft' for safety
                measure_status = sheet_metadata.get('measure_status', 'Draft')
                
                connection.execute(text("""
                    UPDATE measure_sheets 
                    SET 
                        project_number = :project_number,
                        version = :version,
                        general_notes = :general_notes,
                        manufacturers = :manufacturers,
                        measure_status = :measure_status,
                        created_by = :created_by,
                        final_notes = :final_notes
                    WHERE measure_sheet_id = :measure_id
                """), {
                    "project_number": sheet_metadata.get('project_number', ''),
                    "version": sheet_metadata.get('version', ''),
                    "general_notes": sheet_metadata.get('notes') or sheet_metadata.get('general_notes', ''),
                    "manufacturers": manufacturers_json,
                    "measure_status": measure_status,
                    "created_by": sheet_metadata.get('created_by', ''),
                    "final_notes": payload.get('final_notes', ''),
                    "measure_id": measure_id
                })
                
                # Debug: Log what we're about to save
                print(f"💾 DEBUG: About to save toggle values:")
                print(f"   lift_scaffold: {payload.get('lift_scaffold')} -> {1 if payload.get('lift_scaffold') else 0}")
                print(f"   pool_screen: {payload.get('pool_screen')} -> {1 if payload.get('pool_screen') else 0}")
                print(f"   roof_access: {payload.get('roof_access')} -> {1 if payload.get('roof_access') else 0}")
                print(f"   finance: {payload.get('finance')} -> {1 if payload.get('finance') else 0}")
                print(f"   includes_windows: {payload.get('includes_windows')} -> {1 if payload.get('includes_windows') else 0}")
                print(f"   includes_sgd: {payload.get('includes_sgd')} -> {1 if payload.get('includes_sgd') else 0}")
                print(f"   includes_swing_door: {payload.get('includes_swing_door')} -> {1 if payload.get('includes_swing_door') else 0}")
                print(f"   includes_spec_door: {payload.get('includes_spec_door')} -> {1 if payload.get('includes_spec_door') else 0}")
                print(f"   swing_door_same_material: {payload.get('swing_door_same_material')} -> {1 if payload.get('swing_door_same_material') else 0}")
                print(f"   default_swing_door_same_material: '{payload.get('default_swing_door_same_material', '')}'")
                print(f"   swing_door_same_frame_color: {payload.get('swing_door_same_frame_color')} -> {1 if payload.get('swing_door_same_frame_color') else 0}")
                print(f"   default_swing_door_same_frame_color: '{payload.get('default_swing_door_same_frame_color', '')}'")
                print(f"   spec_door_same_material: {payload.get('spec_door_same_material')} -> {1 if payload.get('spec_door_same_material') else 0}")
                print(f"   default_spec_door_same_material: '{payload.get('default_spec_door_same_material', '')}'")
                
                # Update window defaults and other toggle fields
                connection.execute(text("""
                    UPDATE measure_sheets 
                    SET 
                        includes_windows = :includes_windows,
                        includes_sgd = :includes_sgd,
                        includes_swing_door = :includes_swing_door,
                        includes_spec_door = :includes_spec_door,
                        
                        -- Service options
                        lift_scaffold = :lift_scaffold,
                        pool_screen = :pool_screen,
                        roof_access = :roof_access,
                        finance = :finance,
                        
                        -- Window defaults
                        window_same_material = :window_same_material,
                        default_window_same_material = :default_window_same_material,
                        window_same_glass_rating = :window_same_glass_rating,
                        default_window_same_glass_rating = :default_window_same_glass_rating,
                        window_same_frame_color = :window_same_frame_color,
                        default_window_same_frame_color = :default_window_same_frame_color,
                        window_same_install_method = :window_same_install_method,
                        default_window_same_install_method = :default_window_same_install_method,
                        window_same_glass_makeup = :window_same_glass_makeup,
                        default_window_same_glass_makeup = :default_window_same_glass_makeup,
                        window_same_glass_color = :window_same_glass_color,
                        default_window_same_glass_color = :default_window_same_glass_color,
                        window_same_privacy_glass = :window_same_privacy_glass,
                        default_window_same_privacy_glass = :default_window_same_privacy_glass,
                        window_same_tempered_glass = :window_same_tempered_glass,
                        default_window_same_tempered_glass = :default_window_same_tempered_glass,
                        
                        -- Sliding Glass Door defaults
                        sgd_same_material = :sgd_same_material,
                        default_sgd_same_material = :default_sgd_same_material,
                        sgd_same_glass_rating = :sgd_same_glass_rating,
                        default_sgd_same_glass_rating = :default_sgd_same_glass_rating,
                        sgd_same_hardware_finish = :sgd_same_hardware_finish,
                        default_sgd_same_hardware_finish = :default_sgd_same_hardware_finish,
                        sgd_same_frame_color = :sgd_same_frame_color,
                        default_sgd_same_frame_color = :default_sgd_same_frame_color,
                        sgd_same_glass_makeup = :sgd_same_glass_makeup,
                        default_sgd_same_glass_makeup = :default_sgd_same_glass_makeup,
                        sgd_same_glass_color = :sgd_same_glass_color,
                        default_sgd_same_glass_color = :default_sgd_same_glass_color,
                        sgd_same_tempered_glass = :sgd_same_tempered_glass,
                        default_sgd_same_tempered_glass = :default_sgd_same_tempered_glass,
                        
                        -- Swing Door defaults
                        swing_door_same_material = :swing_door_same_material,
                        default_swing_door_same_material = :default_swing_door_same_material,
                        swing_door_same_frame_color = :swing_door_same_frame_color,
                        default_swing_door_same_frame_color = :default_swing_door_same_frame_color,
                        swing_door_same_glass_rating = :swing_door_same_glass_rating,
                        default_swing_door_same_glass_rating = :default_swing_door_same_glass_rating,
                        swing_door_same_glass_makeup = :swing_door_same_glass_makeup,
                        default_swing_door_same_glass_makeup = :default_swing_door_same_glass_makeup,
                        swing_door_same_glass_color = :swing_door_same_glass_color,
                        default_swing_door_same_glass_color = :default_swing_door_same_glass_color,
                        swing_door_same_privacy_glass = :swing_door_same_privacy_glass,
                        default_swing_door_same_privacy_glass = :default_swing_door_same_privacy_glass,
                        swing_door_same_hardware_finish = :swing_door_same_hardware_finish,
                        default_swing_door_same_hardware_finish = :default_swing_door_same_hardware_finish,
                        swing_door_same_bore_prep = :swing_door_same_bore_prep,
                        default_swing_door_same_bore_prep = :default_swing_door_same_bore_prep,
                        swing_door_same_prefinish = :swing_door_same_prefinish,
                        default_swing_door_same_prefinish = :default_swing_door_same_prefinish,
                        swing_door_same_tempered_glass = :swing_door_same_tempered_glass,
                        default_swing_door_same_tempered_glass = :default_swing_door_same_tempered_glass,
                        
                        -- Specialty Door defaults
                        spec_door_same_material = :spec_door_same_material,
                        default_spec_door_same_material = :default_spec_door_same_material,
                        spec_door_same_frame_color = :spec_door_same_frame_color,
                        default_spec_door_same_frame_color = :default_spec_door_same_frame_color,
                        spec_door_same_glass_rating = :spec_door_same_glass_rating,
                        default_spec_door_same_glass_rating = :default_spec_door_same_glass_rating,
                        spec_door_same_glass_makeup = :spec_door_same_glass_makeup,
                        default_spec_door_same_glass_makeup = :default_spec_door_same_glass_makeup,
                        spec_door_same_glass_color = :spec_door_same_glass_color,
                        default_spec_door_same_glass_color = :default_spec_door_same_glass_color,
                        spec_door_same_privacy_glass = :spec_door_same_privacy_glass,
                        default_spec_door_same_privacy_glass = :default_spec_door_same_privacy_glass,
                        spec_door_same_hardware_finish = :spec_door_same_hardware_finish,
                        default_spec_door_same_hardware_finish = :default_spec_door_same_hardware_finish,
                        spec_door_same_bore_prep = :spec_door_same_bore_prep,
                        default_spec_door_same_bore_prep = :default_spec_door_same_bore_prep,
                        spec_door_same_prefinish = :spec_door_same_prefinish,
                        default_spec_door_same_prefinish = :default_spec_door_same_prefinish,
                        spec_door_same_tempered_glass = :spec_door_same_tempered_glass,
                        default_spec_door_same_tempered_glass = :default_spec_door_same_tempered_glass
                    WHERE measure_sheet_id = :measure_id
                """), {
                    # Product group toggles
                    "includes_windows": 1 if payload.get('includes_windows') else 0,
                    "includes_sgd": 1 if payload.get('includes_sgd') else 0,
                    "includes_swing_door": 1 if payload.get('includes_swing_door') else 0,
                    "includes_spec_door": 1 if payload.get('includes_spec_door') else 0,
                    "lift_scaffold": 1 if payload.get('lift_scaffold') else 0,
                    "pool_screen": 1 if payload.get('pool_screen') else 0,
                    "roof_access": 1 if payload.get('roof_access') else 0,
                    "finance": 1 if payload.get('finance') else 0,
                    
                    # Window defaults
                    "window_same_material": 1 if payload.get('window_same_material') else 0,
                    "default_window_same_material": payload.get('default_window_same_material', ''),
                    "window_same_glass_rating": 1 if payload.get('window_same_glass_rating') else 0,
                    "default_window_same_glass_rating": payload.get('default_window_same_glass_rating', ''),
                    "window_same_frame_color": 1 if payload.get('window_same_frame_color') else 0,
                    "default_window_same_frame_color": payload.get('default_window_same_frame_color', ''),
                    "window_same_install_method": 1 if payload.get('window_same_install_method') else 0,
                    "default_window_same_install_method": payload.get('default_window_same_install_method', ''),
                    "window_same_glass_makeup": 1 if payload.get('window_same_glass_makeup') else 0,
                    "default_window_same_glass_makeup": payload.get('default_window_same_glass_makeup', ''),
                    "window_same_glass_color": 1 if payload.get('window_same_glass_color') else 0,
                    "default_window_same_glass_color": payload.get('default_window_same_glass_color', ''),
                    "window_same_privacy_glass": 1 if payload.get('window_same_privacy_glass') else 0,
                    "default_window_same_privacy_glass": payload.get('default_window_same_privacy_glass', ''),
                    "window_same_tempered_glass": 1 if payload.get('window_same_tempered_glass') else 0,
                    "default_window_same_tempered_glass": payload.get('default_window_same_tempered_glass', ''),
                    
                    # Sliding Glass Door defaults
                    "sgd_same_material": 1 if payload.get('sgd_same_material') else 0,
                    "default_sgd_same_material": payload.get('default_sgd_same_material', ''),
                    "sgd_same_glass_rating": 1 if payload.get('sgd_same_glass_rating') else 0,
                    "default_sgd_same_glass_rating": payload.get('default_sgd_same_glass_rating', ''),
                    "sgd_same_hardware_finish": 1 if payload.get('sgd_same_hardware_finish') else 0,
                    "default_sgd_same_hardware_finish": payload.get('default_sgd_same_hardware_finish', ''),
                    "sgd_same_frame_color": 1 if payload.get('sgd_same_frame_color') else 0,
                    "default_sgd_same_frame_color": payload.get('default_sgd_same_frame_color', ''),
                    "sgd_same_glass_makeup": 1 if payload.get('sgd_same_glass_makeup') else 0,
                    "default_sgd_same_glass_makeup": payload.get('default_sgd_same_glass_makeup', ''),
                    "sgd_same_glass_color": 1 if payload.get('sgd_same_glass_color') else 0,
                    "default_sgd_same_glass_color": payload.get('default_sgd_same_glass_color', ''),
                    "sgd_same_tempered_glass": 1 if payload.get('sgd_same_tempered_glass') else 0,
                    "default_sgd_same_tempered_glass": payload.get('default_sgd_same_tempered_glass', ''),
                    
                    # Swing Door defaults
                    "swing_door_same_material": 1 if payload.get('swing_door_same_material') else 0,
                    "default_swing_door_same_material": payload.get('default_swing_door_same_material', ''),
                    "swing_door_same_frame_color": 1 if payload.get('swing_door_same_frame_color') else 0,
                    "default_swing_door_same_frame_color": payload.get('default_swing_door_same_frame_color', ''),
                    "swing_door_same_glass_rating": 1 if payload.get('swing_door_same_glass_rating') else 0,
                    "default_swing_door_same_glass_rating": payload.get('default_swing_door_same_glass_rating', ''),
                    "swing_door_same_glass_makeup": 1 if payload.get('swing_door_same_glass_makeup') else 0,
                    "default_swing_door_same_glass_makeup": payload.get('default_swing_door_same_glass_makeup', ''),
                    "swing_door_same_glass_color": 1 if payload.get('swing_door_same_glass_color') else 0,
                    "default_swing_door_same_glass_color": payload.get('default_swing_door_same_glass_color', ''),
                    "swing_door_same_privacy_glass": 1 if payload.get('swing_door_same_privacy_glass') else 0,
                    "default_swing_door_same_privacy_glass": payload.get('default_swing_door_same_privacy_glass', ''),
                    "swing_door_same_hardware_finish": 1 if payload.get('swing_door_same_hardware_finish') else 0,
                    "default_swing_door_same_hardware_finish": payload.get('default_swing_door_same_hardware_finish', ''),
                    "swing_door_same_bore_prep": 1 if payload.get('swing_door_same_bore_prep') else 0,
                    "default_swing_door_same_bore_prep": payload.get('default_swing_door_same_bore_prep', ''),
                    "swing_door_same_prefinish": 1 if payload.get('swing_door_same_prefinish') else 0,
                    "default_swing_door_same_prefinish": payload.get('default_swing_door_same_prefinish', ''),
                    "swing_door_same_tempered_glass": 1 if payload.get('swing_door_same_tempered_glass') else 0,
                    "default_swing_door_same_tempered_glass": payload.get('default_swing_door_same_tempered_glass', ''),
                    
                    # Specialty Door defaults
                    "spec_door_same_material": 1 if payload.get('spec_door_same_material') else 0,
                    "default_spec_door_same_material": payload.get('default_spec_door_same_material', ''),
                    "spec_door_same_frame_color": 1 if payload.get('spec_door_same_frame_color') else 0,
                    "default_spec_door_same_frame_color": payload.get('default_spec_door_same_frame_color', ''),
                    "spec_door_same_glass_rating": 1 if payload.get('spec_door_same_glass_rating') else 0,
                    "default_spec_door_same_glass_rating": payload.get('default_spec_door_same_glass_rating', ''),
                    "spec_door_same_glass_makeup": 1 if payload.get('spec_door_same_glass_makeup') else 0,
                    "default_spec_door_same_glass_makeup": payload.get('default_spec_door_same_glass_makeup', ''),
                    "spec_door_same_glass_color": 1 if payload.get('spec_door_same_glass_color') else 0,
                    "default_spec_door_same_glass_color": payload.get('default_spec_door_same_glass_color', ''),
                    "spec_door_same_privacy_glass": 1 if payload.get('spec_door_same_privacy_glass') else 0,
                    "default_spec_door_same_privacy_glass": payload.get('default_spec_door_same_privacy_glass', ''),
                    "spec_door_same_hardware_finish": 1 if payload.get('spec_door_same_hardware_finish') else 0,
                    "default_spec_door_same_hardware_finish": payload.get('default_spec_door_same_hardware_finish', ''),
                    "spec_door_same_bore_prep": 1 if payload.get('spec_door_same_bore_prep') else 0,
                    "default_spec_door_same_bore_prep": payload.get('default_spec_door_same_bore_prep', ''),
                    "spec_door_same_prefinish": 1 if payload.get('spec_door_same_prefinish') else 0,
                    "default_spec_door_same_prefinish": payload.get('default_spec_door_same_prefinish', ''),
                    "spec_door_same_tempered_glass": 1 if payload.get('spec_door_same_tempered_glass') else 0,
                    "default_spec_door_same_tempered_glass": payload.get('default_spec_door_same_tempered_glass', ''),
                    
                    "measure_id": measure_id
                })
                
                print(f"✅ DEBUG: Toggle UPDATE executed successfully")
                
                # Verify what was saved
                verify_result = connection.execute(text("""
                    SELECT swing_door_same_material, default_swing_door_same_material,
                           swing_door_same_frame_color, default_swing_door_same_frame_color,
                           spec_door_same_material, default_spec_door_same_material,
                           spec_door_same_frame_color, default_spec_door_same_frame_color
                    FROM measure_sheets WHERE measure_sheet_id = :measure_id
                """), {"measure_id": measure_id})
                verify_row = verify_result.fetchone()
                if verify_row:
                    print(f"🔍 DEBUG: Verified saved values in database:")
                    print(f"   swing_door_same_material: {verify_row[0]}")
                    print(f"   default_swing_door_same_material: '{verify_row[1]}'")
                    print(f"   swing_door_same_frame_color: {verify_row[2]}")
                    print(f"   default_swing_door_same_frame_color: '{verify_row[3]}'")
                    print(f"   spec_door_same_material: {verify_row[4]}")
                    print(f"   default_spec_door_same_material: '{verify_row[5]}'")
                    print(f"   spec_door_same_frame_color: {verify_row[6]}")
                    print(f"   default_spec_door_same_frame_color: '{verify_row[7]}'")
                
                # Delete existing line items and recreate them
                connection.execute(text("DELETE FROM measure_lines WHERE measure_sheet_id = :measure_id"), 
                                {"measure_id": measure_id})
                
                # Create new line items
                line_items_created = 0
                for i, line_item in enumerate(payload.get('line_items', []), 1):
                    try:
                        self._create_measure_line(connection, measure_id, line_item, i)
                        line_items_created += 1
                    except Exception as e:
                        logger.error(f"Error updating line item {i}: {e}")
                        continue
                
                # NOTE: Removed auto-calculation of toggles based on line items
                # The toggles should be set by the user via the form, not auto-calculated
                # This was causing the toggles to be overwritten after being saved correctly
                
                logger.info(f"✅ Updated measure sheet: {measure_id}")
                return {
                    "success": True,
                    "measure_sheet_id": measure_id,
                    "line_items_updated": line_items_created,
                    "message": f"Measure sheet updated successfully with {line_items_created} line items"
                }
                
        except Exception as e:
            logger.error(f"❌ Error updating measure sheet: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update measure sheet"
            }
    
    def _validate_payload(self, customer_info: dict, property_info: dict, sheet_metadata: dict, line_items: list) -> list:
        """Validate the payload data"""
        errors = []
        
        # Validate customer info (contact info only)
        required_customer_fields = ['first_name', 'last_name']
        for field in required_customer_fields:
            if not customer_info.get(field):
                errors.append(f"Customer {field.replace('_', ' ')} is required")
        
        # Validate property info
        required_property_fields = ['address', 'city', 'state', 'zip']
        for field in required_property_fields:
            if not property_info.get(field):
                errors.append(f"Property {field.replace('_', ' ')} is required")
        
        # Validate sheet metadata
        if not sheet_metadata.get('created_by'):
            errors.append("Created by is required")
        
        # Validate line items
        if not line_items:
            errors.append("At least one line item is required")
        
        return errors
    
    def _get_or_create_customer(self, connection, customer_info: dict) -> str:
        """Get existing customer ID or create new customer by name"""
        # Check if customer exists by name (first + last name)
        first_name = customer_info.get('first_name', '').strip()
        last_name = customer_info.get('last_name', '').strip()
        
        if first_name and last_name:
            result = connection.execute(
                text("SELECT customer_id FROM customers WHERE first_name = :first_name AND last_name = :last_name"), 
                {"first_name": first_name, "last_name": last_name}
            ).fetchone()
            if result:
                logger.info(f"✅ Found existing customer by name: {result[0]}")
                return str(result[0])
        
        # Create new customer (only contact info, no address)
        logger.info("🆕 Creating new customer")
        connection.execute(text("""
            INSERT INTO customers (first_name, last_name, primary_phone, email, address, city, state, zip)
            VALUES (:first_name, :last_name, :phone, :email, :address, :city, :state, :zip)
        """), {
            "first_name": first_name,
            "last_name": last_name,
            "phone": customer_info.get('phone', ''),
            "email": customer_info.get('email', ''),
            "address": '',  # Empty string for old schema compatibility
            "city": '',     # Empty string for old schema compatibility
            "state": '',    # Empty string for old schema compatibility
            "zip": ''       # Empty string for old schema compatibility
        })
        
        # Get the new customer ID (MySQL syntax)
        result = connection.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        customer_id = str(result[0])
        logger.info(f"✅ Created new customer: {customer_id}")
        return customer_id
    
    def _get_or_create_property(self, connection, customer_id: str, property_info: dict) -> str:
        """Get existing property ID or create new property for customer"""
        # Check if property exists by exact address match
        address = property_info.get('address', '').strip()
        city = property_info.get('city', '').strip()
        state = property_info.get('state', '').strip()
        zip_code = property_info.get('zip', '').strip()
        
        if address and city and state and zip_code:
            result = connection.execute(
                text("""
                    SELECT property_id FROM properties
                    WHERE customer_id = :customer_id
                    AND address = :address
                    AND city = :city
                    AND state = :state
                    AND zip = :zip_code
                """),
                {
                    "customer_id": customer_id,
                    "address": address,
                    "city": city,
                    "state": state,
                    "zip_code": zip_code
                }
            ).fetchone()
            if result:
                logger.info(f"✅ Found existing property: {result[0]}")
                return str(result[0])
        
        # Create new property
        logger.info("🆕 Creating new property")
        connection.execute(text("""
            INSERT INTO properties (customer_id, address, city, state, zip)
            VALUES (:customer_id, :address, :city, :state, :zip_code)
        """), {
            "customer_id": customer_id,
            "address": address,
            "city": city,
            "state": state,
            "zip_code": zip_code
        })
        
        # Get the new property ID (MySQL syntax)
        result = connection.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        property_id = str(result[0])
        logger.info(f"✅ Created new property: {property_id}")
        return property_id
    
    def search_customer_by_name(self, first_name: str, last_name: str) -> dict:
        """Search for existing customer by name and return their properties"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Search for customer by name
                result = connection.execute(
                    text("""
                        SELECT customer_id, first_name, last_name, email, primary_phone
                        FROM customers 
                        WHERE first_name = :first_name AND last_name = :last_name
                    """), 
                    {"first_name": first_name.strip(), "last_name": last_name.strip()}
                ).fetchone()
                
                if not result:
                    return {
                        "found": False,
                        "message": "Customer not found"
                    }
                
                customer_id = str(result[0])
                
                # Get customer's properties
                properties_result = connection.execute(
                    text("""
                        SELECT property_id, address, city, state, zip
                        FROM properties
                        WHERE customer_id = :customer_id
                        ORDER BY address
                    """),
                    {"customer_id": customer_id}
                ).fetchall()
                
                properties = []
                for prop in properties_result:
                    properties.append({
                        "property_id": str(prop[0]),
                        "address": prop[1],
                        "city": prop[2],
                        "state": prop[3],
                        "zip": prop[4],
                        "nickname": prop[5] or ""
                    })
                
                return {
                    "found": True,
                    "customer": {
                        "customer_id": customer_id,
                        "first_name": result[1],
                        "last_name": result[2],
                        "email": result[3],
                        "phone": result[4]
                    },
                    "properties": properties,
                    "message": f"Found customer with {len(properties)} properties"
                }
                
        except Exception as e:
            logger.error(f"❌ Error searching customer: {str(e)}")
            return {
                "found": False,
                "error": str(e),
                "message": "Error searching for customer"
            }
    
    def _create_measure_sheet(self, connection, customer_id: str, property_id: str, payload: dict) -> str:
        """Create a new measure sheet record"""
        # Insert initial measure sheet
        connection.execute(text("""
            INSERT INTO measure_sheets (customer_id, property_id, branch, project_number, version, measure_status, created_at, created_by)
            VALUES (:customer_id, :property_id, :branch, :project_number, :version, :measure_status, NOW(), :created_by)
        """), {
            "customer_id": customer_id,
            "property_id": property_id,
            "branch": payload.get('sheet_metadata', {}).get('branch', 'Tampa'),  # Default to Tampa if not provided
            "project_number": payload.get('sheet_metadata', {}).get('project_number', ''),
            "version": int(payload.get('sheet_metadata', {}).get('version', 1)),  # Convert to int, default to version 1 for new sheets
            "measure_status": 'Draft',  # Hardcoded to Draft as specified
            "created_by": payload.get('sheet_metadata', {}).get('created_by', 'Unknown')
        })
        
        # Get the new measure sheet ID (MySQL syntax)
        result = connection.execute(text("SELECT LAST_INSERT_ID()")).fetchone()
        measure_sheet_id = str(result[0])
        
        # Use defaults from payload (user's answers to product group questions)
        # Convert boolean True to 1, anything else (False, None, missing) to 0
        includes_windows = 1 if payload.get('includes_windows') is True else 0
        includes_sgd = 1 if payload.get('includes_sgd') is True else 0
        includes_swing_door = 1 if payload.get('includes_swing_door') is True else 0
        includes_spec_door = 1 if payload.get('includes_spec_door') is True else 0
        
        # Convert manufacturers list to JSON string
        manufacturers = payload.get('sheet_metadata', {}).get('manufacturers', [])
        # Ensure it's a list (handle both array and single value)
        if not isinstance(manufacturers, list):
            manufacturers = [manufacturers] if manufacturers else []
        manufacturers_json = json.dumps(manufacturers) if manufacturers else None
        
        # Update measure sheet with all specifications using correct column names
        connection.execute(text("""
            UPDATE measure_sheets 
            SET 
                -- General fields
                project_number = :project_number,
                version = :version,
                general_notes = :general_notes,
                manufacturers = :manufacturers,
                includes_windows = :includes_windows,
                includes_sgd = :includes_sgd,
                includes_swing_door = :includes_swing_door,
                includes_spec_door = :includes_spec_door,
                
                -- Service options
                lift_scaffold = :lift_scaffold,
                pool_screen = :pool_screen,
                roof_access = :roof_access,
                finance = :finance,
                
                -- Window defaults
                window_same_material = :window_same_material,
                default_window_same_material = :default_window_same_material,
                window_same_glass_rating = :window_same_glass_rating,
                default_window_same_glass_rating = :default_window_same_glass_rating,
                window_same_frame_color = :window_same_frame_color,
                default_window_same_frame_color = :default_window_same_frame_color,
                window_same_install_method = :window_same_install_method,
                default_window_same_install_method = :default_window_same_install_method,
                
                -- Sliding Glass Door defaults
                sgd_same_material = :sgd_same_material,
                default_sgd_same_material = :default_sgd_same_material,
                sgd_same_glass_rating = :sgd_same_glass_rating,
                default_sgd_same_glass_rating = :default_sgd_same_glass_rating,
                sgd_same_hardware_finish = :sgd_same_hardware_finish,
                default_sgd_same_hardware_finish = :default_sgd_same_hardware_finish,
                sgd_same_frame_color = :sgd_same_frame_color,
                default_sgd_same_frame_color = :default_sgd_same_frame_color,
                
                -- Swing Door defaults
                swing_door_same_prefinish = :swing_door_same_prefinish,
                default_swing_door_same_prefinish = :default_swing_door_same_prefinish,
                swing_door_same_hardware_finish = :swing_door_same_hardware_finish,
                default_swing_door_same_hardware_finish = :default_swing_door_same_hardware_finish,
                swing_door_same_bore_prep = :swing_door_same_bore_prep,
                default_swing_door_same_bore_prep = :default_swing_door_same_bore_prep,
                
                -- Specialty Door defaults
                spec_door_same_prefinish = :spec_door_same_prefinish,
                default_spec_door_same_prefinish = :default_spec_door_same_prefinish,
                spec_door_same_hardware_finish = :spec_door_same_hardware_finish,
                default_spec_door_same_hardware_finish = :default_spec_door_same_hardware_finish,
                spec_door_same_bore_prep = :spec_door_same_bore_prep,
                default_spec_door_same_bore_prep = :default_spec_door_same_bore_prep
            WHERE measure_sheet_id = :measure_sheet_id
        """), {
            # General fields
            "project_number": payload.get('sheet_metadata', {}).get('project_number', ''),
            "version": int(payload.get('sheet_metadata', {}).get('version', 1)),  # Convert to int, default to version 1 for new sheets
            "general_notes": payload.get('sheet_metadata', {}).get('notes', ''),
            "manufacturers": manufacturers_json,   # JSON string
            "includes_windows": includes_windows,  # tinyint: 1 for Yes, 0 for No
            "includes_sgd": includes_sgd,      # tinyint: 1 for Yes, 0 for No
            "includes_swing_door": includes_swing_door,  # tinyint: 1 for Yes, 0 for No
            "includes_spec_door": includes_spec_door,  # tinyint: 1 for Yes, 0 for No
            
            # Service options
            "lift_scaffold": 1 if payload.get('lift_scaffold', False) else 0,
            "pool_screen": 1 if payload.get('pool_screen', False) else 0,
            "roof_access": 1 if payload.get('roof_access', False) else 0,
            "finance": 1 if payload.get('finance', False) else 0,
            
            # Window defaults - convert boolean to 1/0
            "window_same_material": 1 if payload.get('window_same_material') is True else 0,
            "default_window_same_material": payload.get('default_window_same_material', ''),
            "window_same_glass_rating": 1 if payload.get('window_same_glass_rating') is True else 0,
            "default_window_same_glass_rating": payload.get('default_window_same_glass_rating', ''),
            "window_same_frame_color": 1 if payload.get('window_same_frame_color') is True else 0,
            "default_window_same_frame_color": payload.get('default_window_same_frame_color', ''),
            "window_same_install_method": 1 if payload.get('window_same_install_method') is True else 0,
            "default_window_same_install_method": payload.get('default_window_same_install_method', ''),

            # Sliding Glass Door defaults - convert boolean to 1/0
            "sgd_same_material": 1 if payload.get('sgd_same_material') is True else 0,
            "default_sgd_same_material": payload.get('default_sgd_same_material', ''),
            "sgd_same_glass_rating": 1 if payload.get('sgd_same_glass_rating') is True else 0,
            "default_sgd_same_glass_rating": payload.get('default_sgd_same_glass_rating', ''),
            "sgd_same_hardware_finish": 1 if payload.get('sgd_same_hardware_finish') is True else 0,
            "default_sgd_same_hardware_finish": payload.get('default_sgd_same_hardware_finish', ''),
            "sgd_same_frame_color": 1 if payload.get('sgd_same_frame_color') is True else 0,
            "default_sgd_same_frame_color": payload.get('default_sgd_same_frame_color', ''),

            # Swing Door defaults - convert boolean to 1/0
            "swing_door_same_prefinish": 1 if payload.get('swing_door_same_prefinish') is True else 0,
            "default_swing_door_same_prefinish": payload.get('default_swing_door_same_prefinish', ''),
            "swing_door_same_hardware_finish": 1 if payload.get('swing_door_same_hardware_finish') is True else 0,
            "default_swing_door_same_hardware_finish": payload.get('default_swing_door_same_hardware_finish', ''),
            "swing_door_same_bore_prep": 1 if payload.get('swing_door_same_bore_prep') is True else 0,
            "default_swing_door_same_bore_prep": payload.get('default_swing_door_same_bore_prep', ''),

            # Specialty Door defaults - convert boolean to 1/0
            "spec_door_same_prefinish": 1 if payload.get('spec_door_same_prefinish') is True else 0,
            "default_spec_door_same_prefinish": payload.get('default_spec_door_same_prefinish', ''),
            "spec_door_same_hardware_finish": 1 if payload.get('spec_door_same_hardware_finish') is True else 0,
            "default_spec_door_same_hardware_finish": payload.get('default_spec_door_same_hardware_finish', ''),
            "spec_door_same_bore_prep": 1 if payload.get('spec_door_same_bore_prep') is True else 0,
            "default_spec_door_same_bore_prep": payload.get('default_spec_door_same_bore_prep', ''),
            
            "measure_sheet_id": measure_sheet_id
        })
        
        logger.info(f"✅ Created measure sheet: {measure_sheet_id}")
        return measure_sheet_id
    
    def _create_measure_line(self, connection, measure_sheet_id: str, line_item: dict, line_item_number: int):
        """Create both Initial and Final measure line records"""
        print(f"DEBUG: _create_measure_line called for line {line_item_number}")
        print(f"DEBUG: Raw line_item data: {line_item}")

        # Get measure sheet defaults from database
        defaults_query = text("""
            SELECT
                window_same_material, default_window_same_material,
                window_same_glass_rating, default_window_same_glass_rating,
                window_same_frame_color, default_window_same_frame_color,
                window_same_install_method, default_window_same_install_method,
                window_same_glass_makeup, default_window_same_glass_makeup,
                window_same_glass_color, default_window_same_glass_color,
                window_same_privacy_glass, default_window_same_privacy_glass,
                window_same_tempered_glass, default_window_same_tempered_glass,
                sgd_same_material, default_sgd_same_material,
                sgd_same_glass_rating, default_sgd_same_glass_rating,
                sgd_same_hardware_finish, default_sgd_same_hardware_finish,
                sgd_same_frame_color, default_sgd_same_frame_color,
                sgd_same_glass_makeup, default_sgd_same_glass_makeup,
                sgd_same_glass_color, default_sgd_same_glass_color,
                sgd_same_tempered_glass, default_sgd_same_tempered_glass,
                swing_door_same_material, default_swing_door_same_material,
                swing_door_same_frame_color, default_swing_door_same_frame_color,
                swing_door_same_glass_rating, default_swing_door_same_glass_rating,
                swing_door_same_glass_makeup, default_swing_door_same_glass_makeup,
                swing_door_same_glass_color, default_swing_door_same_glass_color,
                swing_door_same_privacy_glass, default_swing_door_same_privacy_glass,
                swing_door_same_hardware_finish, default_swing_door_same_hardware_finish,
                swing_door_same_bore_prep, default_swing_door_same_bore_prep,
                swing_door_same_prefinish, default_swing_door_same_prefinish,
                swing_door_same_tempered_glass, default_swing_door_same_tempered_glass,
                spec_door_same_material, default_spec_door_same_material,
                spec_door_same_frame_color, default_spec_door_same_frame_color,
                spec_door_same_glass_rating, default_spec_door_same_glass_rating,
                spec_door_same_glass_makeup, default_spec_door_same_glass_makeup,
                spec_door_same_glass_color, default_spec_door_same_glass_color,
                spec_door_same_privacy_glass, default_spec_door_same_privacy_glass,
                spec_door_same_hardware_finish, default_spec_door_same_hardware_finish,
                spec_door_same_bore_prep, default_spec_door_same_bore_prep,
                spec_door_same_prefinish, default_spec_door_same_prefinish,
                spec_door_same_tempered_glass, default_spec_door_same_tempered_glass
            FROM measure_sheets
            WHERE measure_sheet_id = :measure_sheet_id
        """)

        defaults_result = connection.execute(defaults_query, {"measure_sheet_id": measure_sheet_id}).fetchone()

        # Add temporary pinpoint log as requested by user
        # Check all numeric fields for empty values (debugging)
        def _dbg(name, val):
            if val is None or (isinstance(val, str) and not val.strip()):
                logger.info(f"[NUM-EMPTY] {name}={val!r}")

        for k in ("width_initial", "height_initial", "rough_width", "rough_height", "cutdown_height", "leg_height_initial", "grid_vertical_qty", "grid_horizontal_qty"):
            _dbg(k, line_item.get(k))
        
        # Helper function to safely convert to float
        def safe_float(value, default=None):
            # Handle None, empty strings, and common placeholder values
            if value is None or value == '' or str(value).strip() in ['', '-', '--', 'N/A', 'n/a', 'None', 'null']:
                return default
            
            # Convert to string, strip whitespace, and remove commas
            value_str = str(value).strip().replace(',', '')
            
            # Check if it's empty after cleaning
            if value_str == '':
                return default
            
            try:
                result = float(value_str)
                return result
            except (ValueError, TypeError):
                return default
        
        # Helper function to safely convert to int
        def safe_int(value, default=0):
            if value is None or value == '':
                return default
            try:
                return int(value)
            except (ValueError, TypeError):
                return default
        
        # Helper function to safely convert to int (enhanced version)
        def safe_int_enhanced(value, default=None):
            if value is None or value == '' or str(value).strip() in ['', '-', '--', 'N/A', 'n/a', 'None', 'null']:
                return default
            try:
                # First try to convert to float, then to int
                float_val = safe_float(value, default)
                if float_val is not None:
                    return int(float_val)
                return default
            except (ValueError, TypeError):
                return default

        # Apply measure sheet defaults to line item based on product type
        product_type = line_item.get('product_type', line_item.get('type', ''))

        if defaults_result:
            logger.info(f"📋 Applying defaults for product type: {product_type}")

            if product_type == 'Windows':
                # Apply window defaults
                if defaults_result[0] and not line_item.get('material_type'):  # window_same_material
                    line_item['material_type'] = defaults_result[1] or ''  # default_window_same_material
                    logger.info(f"  ✓ Applied window material_type: {line_item['material_type']}")

                if defaults_result[2] and not line_item.get('glass_rating'):  # window_same_glass_rating
                    line_item['glass_rating'] = defaults_result[3] or ''  # default_window_same_glass_rating
                    logger.info(f"  ✓ Applied window glass_rating: {line_item['glass_rating']}")

                if defaults_result[4] and not line_item.get('frame_color'):  # window_same_frame_color
                    line_item['frame_color'] = defaults_result[5] or ''  # default_window_same_frame_color
                    logger.info(f"  ✓ Applied window frame_color: {line_item['frame_color']}")

                if defaults_result[6] and not line_item.get('fin_flange'):  # window_same_install_method
                    line_item['fin_flange'] = defaults_result[7] or ''  # default_window_same_install_method
                    logger.info(f"  ✓ Applied window fin_flange: {line_item['fin_flange']}")

                if defaults_result[8] and not line_item.get('glass_make_up'):  # window_same_glass_makeup
                    line_item['glass_make_up'] = defaults_result[9] or ''  # default_window_same_glass_makeup
                    logger.info(f"  ✓ Applied window glass_make_up: {line_item['glass_make_up']}")

                if defaults_result[10] and not line_item.get('glass_color'):  # window_same_glass_color
                    line_item['glass_color'] = defaults_result[11] or ''  # default_window_same_glass_color
                    logger.info(f"  ✓ Applied window glass_color: {line_item['glass_color']}")

                if defaults_result[12] and not line_item.get('privacy_glass'):  # window_same_privacy_glass
                    line_item['privacy_glass'] = defaults_result[13] or ''  # default_window_same_privacy_glass
                    logger.info(f"  ✓ Applied window privacy_glass: {line_item['privacy_glass']}")

                # Apply tempered glass default: if toggle is Yes, use default value; if No, set to None
                if not line_item.get('tempered_glass'):
                    if defaults_result[14]:  # window_same_tempered_glass is Yes
                        default_tempered = defaults_result[15] or ''
                        if default_tempered:
                            line_item['tempered_glass'] = default_tempered
                            logger.info(f"  ✓ Applied window tempered_glass default: {line_item['tempered_glass']}")
                        else:
                            logger.info(f"  ⚠ Window tempered_glass toggle is Yes but no default value set")
                    else:
                        # Toggle is No - set to None so checkbox is unchecked
                        line_item['tempered_glass'] = None
                        logger.info(f"  ✓ Set window tempered_glass to None (default toggle is No)")

            elif product_type == 'Sliding Glass Door':
                # Apply sliding glass door defaults
                if defaults_result[16] and not line_item.get('material_type'):  # sgd_same_material
                    line_item['material_type'] = defaults_result[17] or ''  # default_sgd_same_material
                    logger.info(f"  ✓ Applied SGD material_type: {line_item['material_type']}")

                if defaults_result[18] and not line_item.get('glass_rating'):  # sgd_same_glass_rating
                    line_item['glass_rating'] = defaults_result[19] or ''  # default_sgd_same_glass_rating
                    logger.info(f"  ✓ Applied SGD glass_rating: {line_item['glass_rating']}")

                if defaults_result[20] and not line_item.get('hardware_finish'):  # sgd_same_hardware_finish
                    line_item['hardware_finish'] = defaults_result[21] or ''  # default_sgd_same_hardware_finish
                    logger.info(f"  ✓ Applied SGD hardware_finish: {line_item['hardware_finish']}")

                if defaults_result[22] and not line_item.get('frame_color'):  # sgd_same_frame_color
                    line_item['frame_color'] = defaults_result[23] or ''  # default_sgd_same_frame_color
                    logger.info(f"  ✓ Applied SGD frame_color: {line_item['frame_color']}")

                if defaults_result[24] and not line_item.get('glass_make_up'):  # sgd_same_glass_makeup
                    line_item['glass_make_up'] = defaults_result[25] or ''  # default_sgd_same_glass_makeup
                    logger.info(f"  ✓ Applied SGD glass_make_up: {line_item['glass_make_up']}")

                if defaults_result[26] and not line_item.get('glass_color'):  # sgd_same_glass_color
                    line_item['glass_color'] = defaults_result[27] or ''  # default_sgd_same_glass_color
                    logger.info(f"  ✓ Applied SGD glass_color: {line_item['glass_color']}")

                # Apply tempered glass default: if toggle is Yes, use default value; if No, set to None
                if not line_item.get('tempered_glass'):
                    if defaults_result[28]:  # sgd_same_tempered_glass is Yes
                        default_tempered = defaults_result[29] or ''
                        if default_tempered:
                            line_item['tempered_glass'] = default_tempered
                            logger.info(f"  ✓ Applied SGD tempered_glass default: {line_item['tempered_glass']}")
                        else:
                            logger.info(f"  ⚠ SGD tempered_glass toggle is Yes but no default value set")
                    else:
                        # Toggle is No - set to None so checkbox is unchecked
                        line_item['tempered_glass'] = None
                        logger.info(f"  ✓ Set SGD tempered_glass to None (default toggle is No)")

            elif product_type == 'Swing Door':
                # Apply swing door defaults
                if defaults_result[30] and not line_item.get('material_type'):  # swing_door_same_material
                    line_item['material_type'] = defaults_result[31] or ''  # default_swing_door_same_material
                    logger.info(f"  ✓ Applied Swing Door material_type: {line_item['material_type']}")

                if defaults_result[32] and not line_item.get('frame_color'):  # swing_door_same_frame_color
                    line_item['frame_color'] = defaults_result[33] or ''  # default_swing_door_same_frame_color
                    logger.info(f"  ✓ Applied Swing Door frame_color: {line_item['frame_color']}")

                if defaults_result[34] and not line_item.get('glass_rating'):  # swing_door_same_glass_rating
                    line_item['glass_rating'] = defaults_result[35] or ''  # default_swing_door_same_glass_rating
                    logger.info(f"  ✓ Applied Swing Door glass_rating: {line_item['glass_rating']}")

                if defaults_result[36] and not line_item.get('glass_make_up'):  # swing_door_same_glass_makeup
                    line_item['glass_make_up'] = defaults_result[37] or ''  # default_swing_door_same_glass_makeup
                    logger.info(f"  ✓ Applied Swing Door glass_make_up: {line_item['glass_make_up']}")

                if defaults_result[38] and not line_item.get('glass_color'):  # swing_door_same_glass_color
                    line_item['glass_color'] = defaults_result[39] or ''  # default_swing_door_same_glass_color
                    logger.info(f"  ✓ Applied Swing Door glass_color: {line_item['glass_color']}")

                if defaults_result[40] and not line_item.get('privacy_glass'):  # swing_door_same_privacy_glass
                    line_item['privacy_glass'] = defaults_result[41] or ''  # default_swing_door_same_privacy_glass
                    logger.info(f"  ✓ Applied Swing Door privacy_glass: {line_item['privacy_glass']}")

                if defaults_result[42] and not line_item.get('hardware_finish'):  # swing_door_same_hardware_finish
                    line_item['hardware_finish'] = defaults_result[43] or ''  # default_swing_door_same_hardware_finish
                    logger.info(f"  ✓ Applied Swing Door hardware_finish: {line_item['hardware_finish']}")

                if defaults_result[44] and not line_item.get('bore_prep'):  # swing_door_same_bore_prep
                    line_item['bore_prep'] = defaults_result[45] or ''  # default_swing_door_same_bore_prep
                    logger.info(f"  ✓ Applied Swing Door bore_prep: {line_item['bore_prep']}")

                if defaults_result[46] and not line_item.get('door_finish'):  # swing_door_same_prefinish
                    line_item['door_finish'] = defaults_result[47] or ''  # default_swing_door_same_prefinish
                    logger.info(f"  ✓ Applied Swing Door door_finish: {line_item['door_finish']}")

                # Apply tempered glass default: if toggle is Yes, use default value; if No, set to None
                if not line_item.get('tempered_glass'):
                    if defaults_result[48]:  # swing_door_same_tempered_glass is Yes
                        default_tempered = defaults_result[49] or ''
                        if default_tempered:
                            line_item['tempered_glass'] = default_tempered
                            logger.info(f"  ✓ Applied Swing Door tempered_glass default: {line_item['tempered_glass']}")
                        else:
                            logger.info(f"  ⚠ Swing Door tempered_glass toggle is Yes but no default value set")
                    else:
                        # Toggle is No - set to None so checkbox is unchecked
                        line_item['tempered_glass'] = None
                        logger.info(f"  ✓ Set Swing Door tempered_glass to None (default toggle is No)")

            elif product_type == 'Specialty Door':
                # Apply specialty door defaults
                if defaults_result[50] and not line_item.get('material_type'):  # spec_door_same_material
                    line_item['material_type'] = defaults_result[51] or ''  # default_spec_door_same_material
                    logger.info(f"  ✓ Applied Specialty Door material_type: {line_item['material_type']}")

                if defaults_result[52] and not line_item.get('frame_color'):  # spec_door_same_frame_color
                    line_item['frame_color'] = defaults_result[53] or ''  # default_spec_door_same_frame_color
                    logger.info(f"  ✓ Applied Specialty Door frame_color: {line_item['frame_color']}")

                if defaults_result[54] and not line_item.get('glass_rating'):  # spec_door_same_glass_rating
                    line_item['glass_rating'] = defaults_result[55] or ''  # default_spec_door_same_glass_rating
                    logger.info(f"  ✓ Applied Specialty Door glass_rating: {line_item['glass_rating']}")

                if defaults_result[56] and not line_item.get('glass_make_up'):  # spec_door_same_glass_makeup
                    line_item['glass_make_up'] = defaults_result[57] or ''  # default_spec_door_same_glass_makeup
                    logger.info(f"  ✓ Applied Specialty Door glass_make_up: {line_item['glass_make_up']}")

                if defaults_result[58] and not line_item.get('glass_color'):  # spec_door_same_glass_color
                    line_item['glass_color'] = defaults_result[59] or ''  # default_spec_door_same_glass_color
                    logger.info(f"  ✓ Applied Specialty Door glass_color: {line_item['glass_color']}")

                if defaults_result[60] and not line_item.get('privacy_glass'):  # spec_door_same_privacy_glass
                    line_item['privacy_glass'] = defaults_result[61] or ''  # default_spec_door_same_privacy_glass
                    logger.info(f"  ✓ Applied Specialty Door privacy_glass: {line_item['privacy_glass']}")

                if defaults_result[62] and not line_item.get('hardware_finish'):  # spec_door_same_hardware_finish
                    line_item['hardware_finish'] = defaults_result[63] or ''  # default_spec_door_same_hardware_finish
                    logger.info(f"  ✓ Applied Specialty Door hardware_finish: {line_item['hardware_finish']}")

                if defaults_result[64] and not line_item.get('bore_prep'):  # spec_door_same_bore_prep
                    line_item['bore_prep'] = defaults_result[65] or ''  # default_spec_door_same_bore_prep
                    logger.info(f"  ✓ Applied Specialty Door bore_prep: {line_item['bore_prep']}")

                if defaults_result[66] and not line_item.get('door_finish'):  # spec_door_same_prefinish
                    line_item['door_finish'] = defaults_result[67] or ''  # default_spec_door_same_prefinish
                    logger.info(f"  ✓ Applied Specialty Door door_finish: {line_item['door_finish']}")

                # Apply tempered glass default: if toggle is Yes, use default value; if No, set to None
                if not line_item.get('tempered_glass'):
                    if defaults_result[68]:  # spec_door_same_tempered_glass is Yes
                        default_tempered = defaults_result[69] or ''
                        if default_tempered:
                            line_item['tempered_glass'] = default_tempered
                            logger.info(f"  ✓ Applied Specialty Door tempered_glass default: {line_item['tempered_glass']}")
                        else:
                            logger.info(f"  ⚠ Specialty Door tempered_glass toggle is Yes but no default value set")
                    else:
                        # Toggle is No - set to None so checkbox is unchecked
                        line_item['tempered_glass'] = None
                        logger.info(f"  ✓ Set Specialty Door tempered_glass to None (default toggle is No)")

        # Prepare the comprehensive data for insertion with V1/V2 compatibility
        line_data = {
            "measure_sheet_id": measure_sheet_id,
            "line_item_number": line_item_number,
            "room": line_item.get('room', ''),
            "product_type": line_item.get('product_type', line_item.get('type', '')),
            "width_initial": safe_float(line_item.get('width_initial') or line_item.get('width')),
            "height_initial": safe_float(line_item.get('height_initial') or line_item.get('height')),
            "quantity": safe_int_enhanced(line_item.get('quantity'), 1),
            "notes": line_item.get('notes', ''),
            "floor": safe_int_enhanced(line_item.get('floor'), 1),
            "size_code": line_item.get('size_code', ''),
            "rough_width": safe_float(line_item.get('rough_width')),
            "rough_height": safe_float(line_item.get('rough_height')),
            "leg_height_initial": safe_float(line_item.get('leg_height_initial') or line_item.get('leg_height')),
            "cutdown_height": safe_float(line_item.get('cutdown_height') or line_item.get('cut_down')),
            "cutdown_required": 1 if line_item.get('cutdown_required') == 'Yes' else (0 if line_item.get('cutdown_required') == 'No' else None),
            "unit_type": line_item.get('unit_type', ''),
            "material_type": line_item.get('material_type', ''),
            "frame_color": line_item.get('frame_color', ''),
            "glass_make_up": line_item.get('glass_make_up', ''),
            "glass_rating": line_item.get('glass_rating', ''),
            "glass_color": line_item.get('glass_color', ''),
            "privacy_glass": line_item.get('privacy_glass', 'None'),
            "tempered_glass": line_item.get('tempered_glass', ''),
            "grid_type": line_item.get('grid_type', ''),
            "grid_vertical_qty": safe_int_enhanced(line_item.get('grid_vertical_qty')),
            "grid_horizontal_qty": safe_int_enhanced(line_item.get('grid_horizontal_qty')),
            "hardware_finish": line_item.get('hardware_finish', ''),
            "door_finish": line_item.get('door_finish', ''),
            "bore_prep": line_item.get('bore_prep', ''),
            "frame_depth": safe_float(line_item.get('frame_depth')),
            "track_depth": safe_float(line_item.get('track_depth')),
            "swing_handing": line_item.get('swing_handing', ''),
            "spec_door_decorative_glass": line_item.get('decorative_glass', ''),
            # Convert wocd to integer: handle '1', 1, True as 1, everything else as 0
            "wocd": 1 if line_item.get('wocd') in ['1', 1, True, 'true', 'True'] else 0,
            # Convert mulled to integer: handle '1', 1, True as 1, everything else as 0
            "mulled": 1 if line_item.get('mulled') in ['1', 1, True, 'true', 'True'] else 0,
            # Convert oriel_sash to integer: handle '1', 1, True as 1, everything else as 0
            "oriel_sash": 1 if line_item.get('oriel_sash') in ['1', 1, True, 'true', 'True'] else 0,
            "fin_flange": line_item.get('fin_flange', ''),
            "int_trim": line_item.get('int_trim', ''),
            "int_casing_pattern": line_item.get('int_casing_pattern', ''),
            "ext_trim": line_item.get('ext_trim', ''),
            "ext_casing_pattern": line_item.get('ext_casing_pattern', ''),
            "drywall": line_item.get('drywall', ''),
            "stucco": line_item.get('stucco', ''),
            "lift_scaffold": 1 if line_item.get('lift_scaffold', False) else 0,
            "pool_screen": 1 if line_item.get('pool_screen', False) else 0,
            "roof_access": 1 if line_item.get('roof_access') == 'Yes' else 0,
            "product_mfg": line_item.get('manufacturer', '')
        }
        
        # Debug logging for numeric fields
        numeric_fields = ['width_initial', 'height_initial', 'rough_width', 'rough_height', 
                         'leg_height_initial', 'cutdown_height', 'quantity', 'floor', 
                         'grid_vertical_qty', 'grid_horizontal_qty']
        for field in numeric_fields:
            value = line_data[field]
            logger.info(f"[DEBUG] {field}: value={value!r}, type={type(value).__name__}")
        
        # Create Initial measure line with all columns
        connection.execute(text("""
            INSERT INTO measure_lines (
                measure_sheet_id, line_item_number, room, product_type, width_initial, height_initial,
                quantity, notes, measure_type, floor, size_code, rough_width, rough_height, leg_height_initial, cutdown_height, cutdown_required,
                unit_type, material_type, frame_color, glass_make_up, glass_rating, glass_color, privacy_glass, tempered_glass,
                grid_type, grid_vertical_qty, grid_horizontal_qty, hardware_finish, door_finish, bore_prep, frame_depth, track_depth, swing_handing, spec_door_decorative_glass, wocd, mulled, oriel_sash,
                fin_flange, int_trim, int_casing_pattern, ext_trim, ext_casing_pattern, drywall, stucco, lift_scaffold, pool_screen,
                roof_access, product_mfg
            )
            VALUES (
                :measure_sheet_id, :line_item_number, :room, :product_type, :width_initial, :height_initial, :quantity, :notes, 'Initial',
                :floor, :size_code, :rough_width, :rough_height, :leg_height_initial, :cutdown_height, :cutdown_required, :unit_type, :material_type, :frame_color,
                :glass_make_up, :glass_rating, :glass_color, :privacy_glass, :tempered_glass, :grid_type, :grid_vertical_qty, :grid_horizontal_qty,
                :hardware_finish, :door_finish, :bore_prep, :frame_depth, :track_depth, :swing_handing, :spec_door_decorative_glass, :wocd, :mulled, :oriel_sash, :fin_flange, :int_trim, :int_casing_pattern, :ext_trim, :ext_casing_pattern,
                :drywall, :stucco, :lift_scaffold, :pool_screen, :roof_access, :product_mfg
            )
        """), line_data)
        
        # Create Final measure line (with NULL final measurements)
        # Note: frame_depth, track_depth, fin_flange, and notes are intentionally set to NULL for Final measure lines
        # These will be filled in by the user during the final measure process
        final_line_data = line_data.copy()
        final_line_data['frame_depth'] = None
        final_line_data['track_depth'] = None
        final_line_data['fin_flange'] = ''
        final_line_data['notes'] = ''

        connection.execute(text("""
            INSERT INTO measure_lines (
                measure_sheet_id, line_item_number, room, product_type, width_initial, height_initial,
                quantity, notes, measure_type, floor, size_code, rough_width, rough_height, leg_height_initial, cutdown_height, cutdown_required,
                unit_type, material_type, frame_color, glass_make_up, glass_rating, glass_color, privacy_glass, tempered_glass,
                grid_type, grid_vertical_qty, grid_horizontal_qty, hardware_finish, door_finish, bore_prep, frame_depth, track_depth, swing_handing, spec_door_decorative_glass, wocd, mulled, oriel_sash,
                fin_flange, int_trim, int_casing_pattern, ext_trim, ext_casing_pattern, drywall, stucco, lift_scaffold, pool_screen,
                roof_access, product_mfg
            )
            VALUES (
                :measure_sheet_id, :line_item_number, :room, :product_type, :width_initial, :height_initial, :quantity, :notes, 'Final',
                :floor, :size_code, :rough_width, :rough_height, :leg_height_initial, :cutdown_height, :cutdown_required, :unit_type, :material_type, :frame_color,
                :glass_make_up, :glass_rating, :glass_color, :privacy_glass, :tempered_glass, :grid_type, :grid_vertical_qty, :grid_horizontal_qty,
                :hardware_finish, :door_finish, :bore_prep, :frame_depth, :track_depth, :swing_handing, :spec_door_decorative_glass, :wocd, :mulled, :oriel_sash, :fin_flange, :int_trim, :int_casing_pattern, :ext_trim, :ext_casing_pattern,
                :drywall, :stucco, :lift_scaffold, :pool_screen, :roof_access, :product_mfg
            )
        """), final_line_data)
        
        logger.info(f"✅ Created measure lines for item {line_item_number}")

    def get_database_stats(self) -> Dict:
        """Get database statistics for testing"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                # Count customers
                result = connection.execute(text("SELECT COUNT(*) FROM customers"))
                customer_count = result.fetchone()[0]
                
                # Count measure sheets
                result = connection.execute(text("SELECT COUNT(*) FROM measure_sheets"))
                measure_sheet_count = result.fetchone()[0]
                
                # Count measure lines
                result = connection.execute(text("SELECT COUNT(*) FROM measure_lines"))
                measure_line_count = result.fetchone()[0]
                
                # Count completed final measures
                result = connection.execute(text("SELECT COUNT(*) FROM measure_lines WHERE width_final IS NOT NULL AND height_final IS NOT NULL"))
                completed_finals = result.fetchone()[0]
                
                return {
                    'customers': customer_count,
                    'measure_sheets': measure_sheet_count,
                    'measure_lines': measure_line_count,
                    'completed_finals': completed_finals,
                    'pending_finals': measure_line_count - completed_finals
                }
                
        except Exception as e:
            logger.error(f"Error getting database stats: {str(e)}")
            return {}

def test_measure_sheet_db():
    """Test the Measure Sheet database operations"""
    db = MeasureSheetDB()
    
    print("🔍 Testing Measure Sheet Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Get database stats
    stats = db.get_database_stats()
    print(f"\n📊 Database Statistics:")
    print(f"   Customers: {stats.get('customers', 0)}")
    print(f"   Measure Sheets: {stats.get('measure_sheets', 0)}")
    print(f"   Measure Lines: {stats.get('measure_lines', 0)}")
    print(f"   Completed Finals: {stats.get('completed_finals', 0)}")
    print(f"   Pending Finals: {stats.get('pending_finals', 0)}")
    
    # Get all measure sheets
    measure_sheets = db.get_all_measure_sheets()
    print(f"\n📋 Found {len(measure_sheets)} measure sheets:")
    
    for i, sheet in enumerate(measure_sheets[:5], 1):  # Show first 5
        print(f"   {i}. {sheet['measure_sheet_id']} - {sheet['customer_name']} ({sheet['status']})")
    
    if len(measure_sheets) > 5:
        print(f"   ... and {len(measure_sheets) - 5} more")
    
    # Test getting a specific measure sheet
    if measure_sheets:
        first_sheet = measure_sheets[0]['measure_sheet_id']
        print(f"\n🔍 Testing get_measure_sheet_by_id for: {first_sheet}")
        
        sheet_details = db.get_measure_sheet_by_id(first_sheet)
        if sheet_details:
            print(f"✅ Found measure sheet with {len(sheet_details['lines'])} lines")
            print(f"   Customer: {sheet_details['customer_name']}")
            print(f"   Address: {sheet_details['address']}")
            print(f"   Status: {sheet_details['status']}")
        else:
            print("❌ Could not retrieve measure sheet details")

if __name__ == "__main__":
    test_measure_sheet_db() 