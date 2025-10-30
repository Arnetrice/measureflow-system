"""
Database operations for Window Defaults feature
Handles window-level defaults for measure sheets
"""

from sqlalchemy import text
from typing import List, Dict, Optional
import logging
from .db import db_manager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WindowDefaultsDB:
    """Database operations for Window Defaults feature"""
    
    def __init__(self):
        self.engine = db_manager.get_engine()
        
    def test_connection(self) -> bool:
        """Test database connection"""
        return db_manager.test_connection()
    
    def get_window_defaults_by_measure_sheet_id(self, measure_sheet_id: int) -> Optional[Dict]:
        """Get window defaults for a specific measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                query = text("""
                SELECT 
                    id,
                    measure_sheet_id,
                    same_frame_color,
                    same_vendor,
                    same_glass_color,
                    created_at,
                    updated_at
                FROM window_defaults
                WHERE measure_sheet_id = :measure_sheet_id
                """)
                
                result = connection.execute(query, {"measure_sheet_id": measure_sheet_id}).fetchone()
                
                if not result:
                    return None
                    
                return {
                    'id': result[0],
                    'measure_sheet_id': result[1],
                    'same_frame_color': result[2],
                    'same_vendor': result[3],
                    'same_glass_color': result[4],
                    'created_at': result[5],
                    'updated_at': result[6]
                }
                
        except Exception as e:
            logger.error(f"Error getting window defaults: {str(e)}")
            return None
    
    def create_window_defaults(self, measure_sheet_id: int, defaults: Dict) -> Dict:
        """Create window defaults for a measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                # Check if defaults already exist for this measure sheet
                existing = self.get_window_defaults_by_measure_sheet_id(measure_sheet_id)
                if existing:
                    return {
                        "success": False,
                        "error": "Window defaults already exist for this measure sheet",
                        "message": "Use update_window_defaults instead"
                    }
                
                query = text("""
                INSERT INTO window_defaults (
                    measure_sheet_id, 
                    same_frame_color, 
                    same_vendor, 
                    same_glass_color
                )
                VALUES (
                    :measure_sheet_id, 
                    :same_frame_color, 
                    :same_vendor, 
                    :same_glass_color
                )
                """)
                
                params = {
                    "measure_sheet_id": measure_sheet_id,
                    "same_frame_color": defaults.get('same_frame_color'),
                    "same_vendor": defaults.get('same_vendor'),
                    "same_glass_color": defaults.get('same_glass_color')
                }
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Get the created record
                created_id = result.lastrowid
                created_defaults = self.get_window_defaults_by_measure_sheet_id(measure_sheet_id)
                
                logger.info(f"✅ Created window defaults: {created_id}")
                return {
                    "success": True,
                    "id": created_id,
                    "data": created_defaults,
                    "message": "Window defaults created successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error creating window defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create window defaults"
            }
    
    def update_window_defaults(self, measure_sheet_id: int, defaults: Dict) -> Dict:
        """Update window defaults for a measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                UPDATE window_defaults 
                SET 
                    same_frame_color = :same_frame_color,
                    same_vendor = :same_vendor,
                    same_glass_color = :same_glass_color,
                    updated_at = CURRENT_TIMESTAMP
                WHERE measure_sheet_id = :measure_sheet_id
                """)
                
                params = {
                    "measure_sheet_id": measure_sheet_id,
                    "same_frame_color": defaults.get('same_frame_color'),
                    "same_vendor": defaults.get('same_vendor'),
                    "same_glass_color": defaults.get('same_glass_color')
                }
                
                result = connection.execute(query, params)
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                
                if rows_affected == 0:
                    return {
                        "success": False,
                        "error": "No window defaults found for this measure sheet",
                        "message": "Use create_window_defaults instead"
                    }
                
                # Get the updated record
                updated_defaults = self.get_window_defaults_by_measure_sheet_id(measure_sheet_id)
                
                logger.info(f"✅ Updated window defaults for measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "data": updated_defaults,
                    "message": "Window defaults updated successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error updating window defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update window defaults"
            }
    
    def delete_window_defaults(self, measure_sheet_id: int) -> Dict:
        """Delete window defaults for a measure sheet"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                
                query = text("""
                DELETE FROM window_defaults 
                WHERE measure_sheet_id = :measure_sheet_id
                """)
                
                result = connection.execute(query, {"measure_sheet_id": measure_sheet_id})
                connection.commit()
                
                # Check if any rows were affected
                rows_affected = result.rowcount
                
                if rows_affected == 0:
                    return {
                        "success": False,
                        "error": "No window defaults found for this measure sheet",
                        "message": "Nothing to delete"
                    }
                
                logger.info(f"✅ Deleted window defaults for measure sheet: {measure_sheet_id}")
                return {
                    "success": True,
                    "message": "Window defaults deleted successfully"
                }
                
        except Exception as e:
            logger.error(f"❌ Error deleting window defaults: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to delete window defaults"
            }
    
    def get_all_window_defaults(self) -> List[Dict]:
        """Get all window defaults with measure sheet info"""
        try:
            with db_manager.get_session() as session:
                connection = session.connection()
                query = text("""
                SELECT 
                    wd.id,
                    wd.measure_sheet_id,
                    wd.same_frame_color,
                    wd.same_vendor,
                    wd.same_glass_color,
                    wd.created_at,
                    wd.updated_at,
                    ms.status,
                    CONCAT(c.first_name, ' ', c.last_name) as customer_name
                FROM window_defaults wd
                JOIN measure_sheets ms ON wd.measure_sheet_id = ms.measure_sheet_id
                JOIN customers c ON ms.customer_id = c.customer_id
                ORDER BY wd.created_at DESC
                """)
                
                results = connection.execute(query).fetchall()
                
                window_defaults = []
                for row in results:
                    window_defaults.append({
                        'id': row[0],
                        'measure_sheet_id': row[1],
                        'same_frame_color': row[2],
                        'same_vendor': row[3],
                        'same_glass_color': row[4],
                        'created_at': row[5],
                        'updated_at': row[6],
                        'status': row[7],
                        'customer_name': row[8]
                    })
                
                return window_defaults
                
        except Exception as e:
            logger.error(f"Error getting all window defaults: {str(e)}")
            return []

def test_window_defaults_db():
    """Test the Window Defaults database operations"""
    db = WindowDefaultsDB()
    
    print("🔍 Testing Window Defaults Database...")
    print("=" * 50)
    
    # Test connection
    if not db.test_connection():
        print("❌ Database connection failed!")
        return
    
    print("✅ Database connection successful!")
    
    # Test getting all window defaults
    all_defaults = db.get_all_window_defaults()
    print(f"\n📋 Found {len(all_defaults)} window defaults records:")
    
    for i, defaults in enumerate(all_defaults[:5], 1):  # Show first 5
        print(f"   {i}. Measure Sheet {defaults['measure_sheet_id']} - {defaults['customer_name']}")
        print(f"      Frame Color: {defaults['same_frame_color']}, Vendor: {defaults['same_vendor']}, Glass Color: {defaults['same_glass_color']}")
    
    if len(all_defaults) > 5:
        print(f"   ... and {len(all_defaults) - 5} more")

if __name__ == "__main__":
    test_window_defaults_db() 