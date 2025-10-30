"""
Database operations for Door Defaults feature
Handles door-level defaults for measure sheets
"""

from sqlalchemy import text
from typing import List, Dict, Optional
import logging
from .db import db_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DoorDefaultsDB:
    """Database operations for Door Defaults feature"""
    
    def __init__(self):
        self.engine = db_manager.get_engine()
        
    def test_connection(self) -> bool:
        """Test database connection"""
        return db_manager.test_connection()
    
    def get_door_defaults_by_measure_sheet_id(self, measure_sheet_id: int) -> Optional[Dict]:
        """Get door defaults for a specific measure sheet (excluding soft deleted)"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                query = text("""
                SELECT 
                    id,
                    measure_sheet_id,
                    same_frame_color,
                    same_vendor,
                    same_door_type,
                    same_hinge_side,
                    same_threshold_type,
                    same_weather_stripping,
                    created_at,
                    updated_at
                FROM door_defaults
                WHERE measure_sheet_id = :measure_sheet_id AND is_deleted = FALSE
                """)
                
                result = connection.execute(query, {"measure_sheet_id": measure_sheet_id}).fetchone()
                
                if not result:
                    return None
                    
                return {
                    'id': result[0],
                    'measure_sheet_id': result[1],
                    'same_frame_color': result[2],
                    'same_vendor': result[3],
                    'same_door_type': result[4],
                    'same_hinge_side': result[5],
                    'same_threshold_type': result[6],
                    'same_weather_stripping': result[7],
                    'created_at': result[8],
                    'updated_at': result[9]
                }
                
        except Exception as e:
            logger.error(f"Error getting door defaults: {str(e)}")
            return None
    
    def create_door_defaults(self, measure_sheet_id: int, defaults: Dict) -> Dict:
        """Create door defaults for a measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Check if defaults already exist for this measure sheet
                existing = self.get_door_defaults_by_measure_sheet_id(measure_sheet_id)
                if existing:
                    return {
                        "success": False,
                        "error": "Door defaults already exist for this measure sheet",
                        "message": "Use update_door_defaults instead"
                    }
                
                query = text("""
                INSERT INTO door_defaults (
                    measure_sheet_id, 
                    same_frame_color, 
                    same_vendor, 
                    same_door_type,
                    same_hinge_side,
                    same_threshold_type,
                    same_weather_stripping
                )
                VALUES (
                    :measure_sheet_id, 
                    :same_frame_color, 
                    :same_vendor, 
                    :same_door_type,
                    :same_hinge_side,
                    :same_threshold_type,
                    :same_weather_stripping
                )
                """)
                
                params = {
                    "measure_sheet_id": measure_sheet_id,
                    "same_frame_color": defaults.get('same_frame_color'),
                    "same_vendor": defaults.get('same_vendor'),
                    "same_door_type": defaults.get('same_door_type'),
                    "same_hinge_side": defaults.get('same_hinge_side'),
                    "same_threshold_type": defaults.get('same_threshold_type'),
                    "same_weather_stripping": defaults.get('same_weather_stripping')
                }
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Get the created record
                created_id = result.lastrowid
                created_defaults = self.get_door_defaults_by_measure_sheet_id(measure_sheet_id)
                
                logger.info(f"✅ Created door defaults: {created_id}")
                return {
                    "success": True,
                    "id": created_id,
                    "data": created_defaults,
                    "message": "Door defaults created successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error creating door defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create door defaults"
            }
    
    def update_door_defaults(self, measure_sheet_id: int, defaults: Dict) -> Dict:
        """Update door defaults for a measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                UPDATE door_defaults 
                SET 
                    same_frame_color = :same_frame_color,
                    same_vendor = :same_vendor,
                    same_door_type = :same_door_type,
                    same_hinge_side = :same_hinge_side,
                    same_threshold_type = :same_threshold_type,
                    same_weather_stripping = :same_weather_stripping,
                    updated_at = CURRENT_TIMESTAMP
                WHERE measure_sheet_id = :measure_sheet_id AND is_deleted = FALSE
                """)
                
                params = {
                    "measure_sheet_id": measure_sheet_id,
                    "same_frame_color": defaults.get('same_frame_color'),
                    "same_vendor": defaults.get('same_vendor'),
                    "same_door_type": defaults.get('same_door_type'),
                    "same_hinge_side": defaults.get('same_hinge_side'),
                    "same_threshold_type": defaults.get('same_threshold_type'),
                    "same_weather_stripping": defaults.get('same_weather_stripping')
                }
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                
                if rows_affected == 0:
                    return {
                        "success": False,
                        "error": "No door defaults found for this measure sheet",
                        "message": "Use create_door_defaults instead"
                    }
                
                # Get the updated record
                updated_defaults = self.get_door_defaults_by_measure_sheet_id(measure_sheet_id)
                
                logger.info(f"✅ Updated door defaults for measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "data": updated_defaults,
                    "message": "Door defaults updated successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error updating door defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update door defaults"
            }
    
    def delete_door_defaults(self, measure_sheet_id: int, hard_delete: bool = False) -> Dict:
        """Delete door defaults for a measure sheet (soft delete by default)"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                if hard_delete:
                    # Hard delete
                    query = text("""
                    DELETE FROM door_defaults 
                    WHERE measure_sheet_id = :measure_sheet_id
                    """)
                    params = {"measure_sheet_id": measure_sheet_id}
                else:
                    # Soft delete
                    query = text("""
                    UPDATE door_defaults 
                    SET is_deleted = TRUE, updated_at = CURRENT_TIMESTAMP
                    WHERE measure_sheet_id = :measure_sheet_id AND is_deleted = FALSE
                    """)
                    params = {"measure_sheet_id": measure_sheet_id}
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                
                if rows_affected == 0:
                    return {
                        "success": False,
                        "error": "No door defaults found for this measure sheet",
                        "message": "Nothing to delete"
                    }
                
                delete_type = "hard deleted" if hard_delete else "soft deleted"
                logger.info(f"✅ {delete_type.capitalize()} door defaults for measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "message": f"Door defaults {delete_type} successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error deleting door defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to delete door defaults"
            }
    
    def get_all_door_defaults(self, include_deleted: bool = False) -> List[Dict]:
        """Get all door defaults with measure sheet info"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Build query based on include_deleted parameter
                if include_deleted:
                    where_clause = ""
                else:
                    where_clause = "WHERE dd.is_deleted = FALSE"
                
                query = text(f"""
                SELECT 
                    dd.id,
                    dd.measure_sheet_id,
                    dd.same_frame_color,
                    dd.same_vendor,
                    dd.same_door_type,
                    dd.same_hinge_side,
                    dd.same_threshold_type,
                    dd.same_weather_stripping,
                    dd.created_at,
                    dd.updated_at,
                    dd.is_deleted,
                    ms.status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name
                FROM door_defaults dd
                JOIN measure_sheets ms ON dd.measure_sheet_id = ms.measure_sheet_id
                JOIN customers c ON ms.customer_id = c.customer_id
                {where_clause}
                ORDER BY dd.created_at DESC
                """)
                
                results = connection.execute(query).fetchall()
                
                door_defaults = []
                for row in results:
                    door_defaults.append({
                        'id': row[0],
                        'measure_sheet_id': row[1],
                        'same_frame_color': row[2],
                        'same_vendor': row[3],
                        'same_door_type': row[4],
                        'same_hinge_side': row[5],
                        'same_threshold_type': row[6],
                        'same_weather_stripping': row[7],
                        'created_at': row[8],
                        'updated_at': row[9],
                        'is_deleted': row[10],
                        'status': row[11],
                        'customer_name': row[12]
                    })
                
                return door_defaults
                
        except Exception as e:
            logger.error(f"Error getting all door defaults: {str(e)}")
            return []
    
    def restore_door_defaults(self, measure_sheet_id: int) -> Dict:
        """Restore soft-deleted door defaults"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                UPDATE door_defaults 
                SET is_deleted = FALSE, updated_at = CURRENT_TIMESTAMP
                WHERE measure_sheet_id = :measure_sheet_id AND is_deleted = TRUE
                """)
                
                result = connection.execute(query, {"measure_sheet_id": measure_sheet_id})
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                
                if rows_affected == 0:
                    return {
                        "success": False,
                        "error": "No soft-deleted door defaults found for this measure sheet",
                        "message": "Nothing to restore"
                    }
                
                logger.info(f"✅ Restored door defaults for measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "message": "Door defaults restored successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error restoring door defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to restore door defaults"
            }

def test_door_defaults_db():
    """Test the Door Defaults database operations"""
    db = DoorDefaultsDB()
    
    print("🔍 Testing Door Defaults Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Test getting all door defaults
    all_defaults = db.get_all_door_defaults()
    print(f"\n📋 Found {len(all_defaults)} door defaults records:")
    
    for i, defaults in enumerate(all_defaults[:3], 1):  # Show first 3
        print(f"   {i}. Measure Sheet {defaults['measure_sheet_id']} - {defaults['customer_name']}")
        print(f"      Frame Color: {defaults['same_frame_color']}, Vendor: {defaults['same_vendor']}, Door Type: {defaults['same_door_type']}")
    
    if len(all_defaults) > 3:
        print(f"   ... and {len(all_defaults) - 3} more")
    
    # Test soft delete functionality
    if all_defaults:
        test_measure_sheet_id = all_defaults[0]['measure_sheet_id']
        print(f"\n🧪 Testing soft delete with measure sheet ID: {test_measure_sheet_id}")
        
        # Test soft delete
        result = db.delete_door_defaults(test_measure_sheet_id, hard_delete=False)
        print(f"   Soft delete result: {result['success']}")
        
        # Test restore
        if result['success']:
            restore_result = db.restore_door_defaults(test_measure_sheet_id)
            print(f"   Restore result: {restore_result['success']}")

if __name__ == "__main__":
    test_door_defaults_db() 