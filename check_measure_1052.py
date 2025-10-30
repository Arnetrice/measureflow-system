#!/usr/bin/env python3
"""
Check measure sheet 1052 database values
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.database.db import DatabaseManager
from sqlalchemy import text

def check_measure_1052():
    """Check the database values for measure sheet 1052"""
    
    db_manager = DatabaseManager()
    
    try:
        with db_manager.get_session() as session:
            connection = session.connection()
            
            # Query measure sheet 1052
            query = text("""
            SELECT 
                measure_sheet_id,
                includes_windows,
                includes_sgd,
                includes_swing_door,
                includes_spec_door,
                window_same_material,
                window_same_glass_rating,
                window_same_frame_color,
                window_same_install_method,
                sgd_same_material,
                sgd_same_glass_rating,
                sgd_same_hardware_finish,
                sgd_same_frame_color,
                swing_door_same_prefinish,
                swing_door_same_hardware_finish,
                swing_door_same_bore_prep,
                spec_door_same_prefinish,
                spec_door_same_hardware_finish,
                spec_door_same_bore_prep,
                default_window_same_material,
                default_window_same_glass_rating,
                default_window_same_frame_color,
                default_window_same_install_method,
                default_sgd_same_material,
                default_sgd_same_glass_rating,
                default_sgd_same_hardware_finish,
                default_sgd_same_frame_color,
                default_swing_door_same_prefinish,
                default_swing_door_same_hardware_finish,
                default_swing_door_same_bore_prep,
                default_spec_door_same_prefinish,
                default_spec_door_same_hardware_finish,
                default_spec_door_same_bore_prep
            FROM measure_sheets 
            WHERE measure_sheet_id = '1052'
            """)
            
            result = connection.execute(query).fetchone()
            
            if result:
                print("=== Measure Sheet 1052 Database Values ===")
                print(f"Measure Sheet ID: {result[0]}")
                print()
                print("Product Group Defaults:")
                print(f"  includes_windows: {result[1]}")
                print(f"  includes_sgd: {result[2]}")
                print(f"  includes_swing_door: {result[3]}")
                print(f"  includes_spec_door: {result[4]}")
                print()
                print("Supporting Question Toggles:")
                print(f"  window_same_material: {result[5]}")
                print(f"  window_same_glass_rating: {result[6]}")
                print(f"  window_same_frame_color: {result[7]}")
                print(f"  window_same_install_method: {result[8]}")
                print(f"  sgd_same_material: {result[9]}")
                print(f"  sgd_same_glass_rating: {result[10]}")
                print(f"  sgd_same_hardware_finish: {result[11]}")
                print(f"  sgd_same_frame_color: {result[12]}")
                print(f"  swing_door_same_prefinish: {result[13]}")
                print(f"  swing_door_same_hardware_finish: {result[14]}")
                print(f"  swing_door_same_bore_prep: {result[15]}")
                print(f"  spec_door_same_prefinish: {result[16]}")
                print(f"  spec_door_same_hardware_finish: {result[17]}")
                print(f"  spec_door_same_bore_prep: {result[18]}")
                print()
                print("Default Values:")
                print(f"  default_window_same_material: {result[19]}")
                print(f"  default_window_same_glass_rating: {result[20]}")
                print(f"  default_window_same_frame_color: {result[21]}")
                print(f"  default_window_same_install_method: {result[22]}")
                print(f"  default_sgd_same_material: {result[23]}")
                print(f"  default_sgd_same_glass_rating: {result[24]}")
                print(f"  default_sgd_same_hardware_finish: {result[25]}")
                print(f"  default_sgd_same_frame_color: {result[26]}")
                print(f"  default_swing_door_same_prefinish: {result[27]}")
                print(f"  default_swing_door_same_hardware_finish: {result[28]}")
                print(f"  default_swing_door_same_bore_prep: {result[29]}")
                print(f"  default_spec_door_same_prefinish: {result[30]}")
                print(f"  default_spec_door_same_hardware_finish: {result[31]}")
                print(f"  default_spec_door_same_bore_prep: {result[32]}")
                print()
                
                # Check line items
                line_query = text("""
                SELECT product_type, COUNT(*) as count
                FROM measure_lines 
                WHERE measure_sheet_id = '1052' AND measure_type = 'Initial'
                GROUP BY product_type
                """)
                
                line_results = connection.execute(line_query).fetchall()
                
                print("Line Items by Product Type:")
                for line_result in line_results:
                    print(f"  {line_result[0]}: {line_result[1]} items")
                
            else:
                print("Measure sheet 1052 not found in database")
                
    except Exception as e:
        print(f"Error checking measure sheet 1052: {str(e)}")

if __name__ == "__main__":
    check_measure_1052()

